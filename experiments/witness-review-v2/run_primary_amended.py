"""Collect the prospectively amended primary; never overwrite the first attempt."""

import hashlib
import json
import subprocess
import time
from pathlib import Path

from run import DISABLED, preservation, verdict

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(call, directory, context):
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
        context["model"],
        "--config",
        'model_reasoning_effort="medium"',
        "--cd",
        str(directory / "empty-context"),
        "--output-schema",
        str(EXP / "response-schema.json"),
        "--output-last-message",
        str(output),
    ]
    for override in context["config_overrides"]:
        command.extend(("--config", override))
    command.extend(("--config", "skills.config=" + context["skills_config_toml"]))
    for feature in DISABLED:
        command.extend(("--disable", feature))
    command.append("-")
    try:
        response = subprocess.run(
            command, input=call["prompt"], capture_output=True, text=True, timeout=240, check=False
        )
    except subprocess.TimeoutExpired as error:

        def text(value):
            return value.decode(errors="replace") if isinstance(value, bytes) else value or ""

        return {
            "error": "client_timeout",
            "fatal": True,
            "stdout": text(error.stdout),
            "stderr": text(error.stderr),
            "command": command,
        }
    raw = {
        "command": command,
        "stdout": response.stdout,
        "stderr": response.stderr,
        "exit_code": response.returncode,
    }
    events = []
    for line in response.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    unexpected = [
        e["item"]
        for e in events
        if isinstance(e.get("item"), dict)
        and e["item"].get("type") not in ("agent_message", "reasoning", "error")
    ]
    warnings = response.stdout + response.stderr
    isolation_failure = any(
        marker in warnings
        for marker in (
            "skills context budget",
            "fallback model metadata",
            "Defaulting to fallback metadata",
        )
    )
    raw.update(
        unexpected_items=unexpected,
        isolation_failure=isolation_failure,
        usage=[e["usage"] for e in events if "usage" in e],
        final=output.read_text() if output.is_file() else None,
    )
    raw["fatal"] = bool(response.returncode or unexpected or isolation_failure)
    raw["error"] = (
        "client_or_service_failure"
        if response.returncode
        else "context_or_tool_isolation_failure"
        if unexpected or isolation_failure
        else None
    )
    return raw


def main():
    data = json.loads((EXP / "inputs.json").read_text())
    context = json.loads((EXP / "primary-context.json").read_text())
    preservation(data)
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
    directory = EXP / "runs/02/primary"
    directory.mkdir(parents=True, exist_ok=False)
    for child in ("responses", "empty-context"):
        (directory / child).mkdir()
    manifest = {
        "provider": "primary",
        "role": "prospectively amended primary",
        "model": context["model"],
        "reasoning": "medium",
        "planned": len(data["calls"]),
        "implementation_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "started_unix": time.time(),
        "hashes": {
            name: digest(EXP / name)
            for name in (
                "inputs.json",
                "AMENDMENTS.md",
                "run.py",
                "run_primary_amended.py",
                "primary-context.json",
                "primary-model-catalog.json",
                "response-schema.json",
            )
        },
    }
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    count, fatal = 0, None
    with (directory / "decisions.jsonl").open("x") as stream:
        for call in data["calls"]:
            start = time.perf_counter()
            raw = collect(call, directory, context)
            raw.update(
                call_id=call["id"],
                key=call["key"],
                arm=call["arm"],
                wall_seconds=time.perf_counter() - start,
            )
            path = directory / "responses" / (call["id"] + ".json")
            path.write_text(json.dumps(raw, indent=2) + "\n")
            parsed = verdict(raw.get("final")) if not raw["fatal"] else None
            stream.write(
                json.dumps(
                    {
                        "call_id": call["id"],
                        "key": call["key"],
                        "arm": call["arm"],
                        "parsed": parsed,
                        "valid": parsed is not None,
                        "wall_seconds": raw["wall_seconds"],
                        "raw_sha256": digest(path),
                        "error": raw["error"],
                    }
                )
                + "\n"
            )
            stream.flush()
            count += 1
            print(f"amended primary: recorded {count}/{len(data['calls'])}", flush=True)
            if raw["fatal"]:
                fatal = raw["error"]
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
