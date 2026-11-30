"""Release scientific response fields after terminal collection and private validation.

Local CLI commands, diagnostics and installed-skill paths stay private. Their
original hashes remain in the audit; released content has separate public hashes.
"""

import hashlib
import json
from pathlib import Path

EXP = Path(__file__).resolve().parent
PROVIDERS = {
    "registered_primary": "runs/01/primary",
    "amended_primary": "runs/02/primary",
    "local_replication": "runs/01/local",
}
FIELDS = (
    "call_id",
    "key",
    "arm",
    "wall_seconds",
    "final",
    "fatal",
    "error",
    "usage",
    "request",
    "response",
    "unexpected_items",
    "isolation_failure",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def main():
    validation = json.loads((EXP / "independent-validation.json").read_text())
    assert validation["status"] == "PASS"
    assert validation["summary_sha256"] == sha(EXP / "analysis-summary.json")
    providers = {}
    for name, relative in PROVIDERS.items():
        directory = EXP / relative
        state = json.loads((directory / "state.json").read_text())
        manifest = json.loads((directory / "manifest.json").read_text())
        decisions, responses = [], {}
        for line in (directory / "decisions.jsonl").read_text().splitlines():
            record = json.loads(line)
            raw_path = directory / "responses" / (record["call_id"] + ".json")
            assert sha(raw_path) == record["raw_sha256"]
            raw = json.loads(raw_path.read_text())
            public = {key: raw[key] for key in FIELDS if key in raw}
            # The original registered runner used tool_items for warning events.
            # They are not actual tool calls and may include local diagnostics.
            public["diagnostic_omissions"] = name != "local_replication"
            assert b"/Users/" not in encoded(public)
            record["public_response_sha256"] = hashlib.sha256(encoded(public)).hexdigest()
            decisions.append(record)
            responses[record["call_id"]] = public
        assert len(decisions) == state["recorded"]
        providers[name] = {
            "state": state,
            "manifest": manifest,
            "decisions": decisions,
            "responses": responses,
            "original_manifest_sha256": sha(directory / "manifest.json"),
            "original_decisions_sha256": sha(directory / "decisions.jsonl"),
        }
    report = {
        "schema": "witness-review-public-audit/v1",
        "inputs_sha256": sha(EXP / "inputs.json"),
        "summary_sha256": sha(EXP / "analysis-summary.json"),
        "private_validation_sha256": sha(EXP / "independent-validation.json"),
        "publication_scope": "Scientific prompts, model response bodies, usage, decisions and failure states. CLI commands, stdout/stderr and local skill paths omitted. Original private hashes are provenance receipts, not publicly reproducible byte checks of omitted content. Public response hashes bind the released fields.",
        "providers": providers,
    }
    target = EXP / "public-audit.json"
    if target.exists():
        raise FileExistsError("Preserve the first public export")
    target.write_text(json.dumps(report, indent=2) + "\n")
    print("Exported scientific responses for all three terminal attempts")


if __name__ == "__main__":
    main()
