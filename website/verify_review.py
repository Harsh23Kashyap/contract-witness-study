"""Check every public policy comparison against preserved source evidence."""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "website/dist"
data = json.loads((DIST / "policy-review-data.json").read_text())
audit_path = ROOT / "experiments/witness-review-v2/public-audit.json"
judgments = {}
if audit_path.exists():
    audit = json.loads(audit_path.read_text())
    for record in audit["providers"]["local_replication"]["decisions"]:
        judgments.setdefault(record["key"], {})[record["arm"]] = {
            "answer": record["parsed"],
            "publicResponseSha": record["public_response_sha256"],
        }
assert data["schema"] == 1 and len(data["rows"]) == 153
for name, expected in data["provenance"]["hashes"].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
originals = {}
for collection, source in (
    ("integer", "results/study.json"),
    ("application", "results/applications.json"),
):
    for row in json.loads((ROOT / source).read_text())["rows"]:
        originals[collection + ":" + row["id"]] = row
assert {row["key"] for row in data["rows"]} == set(originals)
for row in data["rows"]:
    original = originals[row["key"]]
    for field, value in original.items():
        assert row[field] == value, (row["key"], field)
    assert row["sourceSha"] == hashlib.sha256((ROOT / row["source"]).read_bytes()).hexdigest()
    content = {k: v for k, v in row.items() if k != "evidenceSha"}
    assert (
        row["evidenceSha"]
        == hashlib.sha256(
            json.dumps(content, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
    )
    assert len(row["examples"]) == 2
    assert row["model_judgments"] == judgments.get(row["key"], {})
    assert set(row["ast"]) == {"pre", "post", "reference_pre", "reference_post"}
    for source in (row["pre"], row["post"], row["reference_pre"], row["reference_post"]):
        ast.parse(source, mode="eval")
print("Verified all 153 public comparisons, source fields, hashes and evidence identities")
