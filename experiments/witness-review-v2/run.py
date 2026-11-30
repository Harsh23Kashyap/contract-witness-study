"""Collect one frozen response per case/arm without outcome-based retries."""

import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
DISABLED = (
    "shell_tool",
    "unified_exec",
    "apps",
    "plugins",
    "memories",
    "browser_use",
    "browser_use_external",
    "computer_use",
    "hooks",
    "multi_agent",
    "view_image",
    "image_generation",
    "code_mode_host",
    "in_app_browser",
    "unbounded_connection_retries",
)
LOCAL_OPTIONS = {"temperature": 0, "seed": 20261130, "num_ctx": 8192, "num_predict": 256}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preservation(data):
    seal = json.loads((EXP / "baseline-seal.json").read_text())
    for name, expected in {**seal["files"], **data["source_hashes"]}.items():
        assert digest(ROOT / name) == expected, name
    registered = subprocess.check_output(
        ["git", "show", f"{data['registration_commit']}:experiments/witness-review-v2/PROTOCOL.md"],
        cwd=ROOT,
    )
    assert registered == (EXP / "PROTOCOL.md").read_bytes()


def verdict(text):
    try:
        item = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(item, dict) or set(item) != {"verdict", "explanation"}:
        return None
    if item["verdict"] not in ("equivalent", "changed", "uncertain"):
        return None
    if not isinstance(item["explanation"], str) or len(item["explanation"]) > 300:
        return None
    return item


def primary(call, directory):
    scratch = directory / "empty-context"
    scratch.mkdir(exist_ok=True)
    output = directory / "responses" / (call["id"] + ".final.json")
    command = [
        "codex",
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--json",
        "--color",
        "never",
        "--model",
        "gpt-6.1-sol",
        "--config",
        'model_reasoning_effort="medium"',
        "--config",
        "project_doc_max_bytes=0",
        "--config",
        'web_search="disabled"',
        "--enable",
        "skip_host_skill_discovery",
        "--cd",
        str(scratch),
        "--output-schema",
        str(EXP / "response-schema.json"),
        "--output-last-message",
        str(output),
    ]
    for feature in DISABLED:
        command.extend(("--disable", feature))
    command.append("-")
    try:
        result = subprocess.run(
            command,
            input=call["prompt"],
            capture_output=True,
            text=True,
            timeout=240,
            check=False,
        )
    except subprocess.TimeoutExpired as error:

        def readable(value):
            return value.decode(errors="replace") if isinstance(value, bytes) else value or ""

        return {
            "command": command,
            "stdout": readable(error.stdout),
            "stderr": readable(error.stderr),
            "error": "client_timeout",
            "fatal": True,
        }
    raw = {
        "command": command,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.returncode,
    }
    events = []
    for line in result.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    tool_items = [
        event["item"]
        for event in events
        if isinstance(event.get("item"), dict)
        and event["item"].get("type") not in ("agent_message", "reasoning", "plan")
    ]
    raw["tool_items"] = tool_items
    raw["usage"] = [event["usage"] for event in events if "usage" in event]
    raw["final"] = output.read_text() if output.is_file() else None
    raw["fatal"] = result.returncode != 0 or bool(tool_items)
    if tool_items:
        raw["error"] = "unexpected_tool_use"
    if result.returncode:
        raw["error"] = "client_or_service_failure"
    return raw


def local(call, directory, data):
    request = {
        "model": "qwen2.5-coder:14b-instruct",
        "messages": [{"role": "user", "content": call["prompt"]}],
        "stream": False,
        "format": data["response_schema"],
        "options": LOCAL_OPTIONS,
    }
    try:
        with urlopen(
            Request(
                "http://127.0.0.1:11434/api/chat",
                data=json.dumps(request).encode(),
                headers={"Content-Type": "application/json"},
            ),
            timeout=300,
        ) as response:
            result = json.load(response)
    except (OSError, ValueError) as error:
        return {"request": request, "error": str(error), "fatal": True}
    return {
        "request": request,
        "response": result,
        "final": result.get("message", {}).get("content"),
        "tool_items": result.get("message", {}).get("tool_calls", []),
        "fatal": bool(result.get("error") or result.get("message", {}).get("tool_calls")),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=("primary", "local"))
    parser.add_argument("--attempt", default="01")
    arguments = parser.parse_args()
    data = json.loads((EXP / "inputs.json").read_text())
    preservation(data)
    # A clean tree binds this execution to reviewed, committed implementation.
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT), (
        "Commit inputs and implementation before inference"
    )
    directory = EXP / "runs" / arguments.attempt / arguments.provider
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "responses").mkdir()
    metadata = {
        "provider": arguments.provider,
        "implementation_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "inputs_sha256": digest(EXP / "inputs.json"),
        "run_source_sha256": digest(Path(__file__)),
        "started_unix": time.time(),
        "planned": len(data["calls"]),
    }
    if arguments.provider == "local":
        with urlopen("http://127.0.0.1:11434/api/tags", timeout=20) as response:
            tag = next(
                m
                for m in json.load(response)["models"]
                if m["name"] == data["local_model"]["model"]["name"]
            )
        assert tag["digest"] == data["local_model"]["model"]["digest"]
        metadata["model_digest"] = tag["digest"]
    (directory / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    count = 0
    fatal = None
    with (directory / "decisions.jsonl").open("x") as stream:
        for index, call in enumerate(data["calls"]):
            # Save the request identity before touching the provider.
            raw_path = directory / "responses" / (call["id"] + ".json")
            start = time.perf_counter()
            result = (
                primary(call, directory)
                if arguments.provider == "primary"
                else local(call, directory, data)
            )
            result.update(
                call_id=call["id"],
                key=call["key"],
                arm=call["arm"],
                wall_seconds=time.perf_counter() - start,
            )
            raw_path.write_text(json.dumps(result, indent=2) + "\n")
            parsed = verdict(result.get("final")) if not result.get("tool_items") else None
            decision = {
                "call_id": call["id"],
                "key": call["key"],
                "arm": call["arm"],
                "parsed": parsed,
                "valid": parsed is not None,
                "wall_seconds": result["wall_seconds"],
                "raw_sha256": digest(raw_path),
                "error": result.get("error"),
            }
            stream.write(json.dumps(decision) + "\n")
            stream.flush()
            count += 1
            # Progress logs deliberately do not expose outcomes for tuning.
            print(f"{arguments.provider}: recorded {index + 1}/{len(data['calls'])}", flush=True)
            if result.get("fatal"):
                fatal = result.get("error", "provider_failure")
                break
    preservation(data)
    state = {
        "status": "complete" if count == len(data["calls"]) and not fatal else "stopped",
        "recorded": count,
        "planned": len(data["calls"]),
        "reason": fatal,
        "finished_unix": time.time(),
    }
    (directory / "state.json").write_text(json.dumps(state, indent=2) + "\n")
    print(json.dumps(state), flush=True)


if __name__ == "__main__":
    main()
