"""Validate application-run hashes, counts and distinguishing assignments."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from validate import predicates

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "results/applications.json").read_text())
for name, digest in data["source_hashes"].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
assert len({r["id"] for r in data["rows"]}) == len(data["rows"])
assert len(data["rows"]) == data["summary"]["evaluated"]
assert Counter(r["classification"] for r in data["rows"]) == data["summary"]["classifications"]
checked = 0
for row in data["rows"]:
    for key in ["domain_loss", "domain_gain", "extra_behavior", "missing_behavior"]:
        result = row["checks"][key]
        if result["status"] == "sat":
            assert predicates(row, result["witness"])[key], (row["id"], key)
            checked += 1
assert checked == data["summary"]["verified_domain_behavior_witnesses"]
print(
    f"Validated {len(data['rows'])} application contracts and {checked} distinguishing assignments"
)
