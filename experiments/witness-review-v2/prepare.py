"""Freeze the complete saved population and matched execution evidence."""

import hashlib
import itertools
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import evaluate, predicates  # noqa: E402

ARMS = ("formulas", "valid_examples", "selected_evidence")
PROBES = ("domain_loss", "domain_gain", "extra_behavior", "missing_behavior")
MODEL = "qwen2.5-coder:14b-instruct"
DIGEST = "9ec8897f747e246e970bc5cfdda85d22f1123dc2e3d34978a010a75968716849"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_originals():
    seal = json.loads((EXP / "baseline-seal.json").read_text())
    for name, expected in seal["files"].items():
        assert digest(ROOT / name) == expected, name
    return len(seal["files"])


def valid_executions(row):
    names = row["inputs"] + row["outputs"]
    values = [0] + [n for k in range(1, 17) for n in (k, -k)]
    result = []
    # Product order follows the declared variables and registered value order.
    for assignment in itertools.product(values, repeat=len(names)):
        item = dict(zip(names, assignment))
        if evaluate(row["reference_pre"], item) and evaluate(row["reference_post"], item):
            result.append(item)
            if len(result) == 2:
                return result
    raise ValueError(f"Fewer than two reference executions: {row['id']}")


def examples(row, positives):
    if row["classification"] == "equivalent":
        return positives, None
    for probe in PROBES:
        check = row["checks"][probe]
        if check["status"] != "sat":
            continue
        witness = check["witness"]
        assert set(witness) == set(row["inputs"] + row["outputs"])
        assert predicates(row, witness)[probe]
        selected = [witness]
        for positive in positives:
            if positive not in selected:
                selected.append(positive)
            if len(selected) == 2:
                return selected, probe
    raise ValueError(f"No independently checked witness: {row['id']}")


def prompt(row, arm, instructions):
    visible = {
        "description": row["requirement"],
        "inputs": row["inputs"],
        "outputs": row["outputs"],
        "reference": {"precondition": row["reference_pre"], "postcondition": row["reference_post"]},
        "candidate": {"precondition": row["pre"], "postcondition": row["post"]},
    }
    if arm != "formulas":
        visible["execution_examples"] = row[arm]
    return instructions + "\n\nContracts to compare:\n" + json.dumps(visible, indent=2)


def fetch_metadata():
    with urlopen("http://127.0.0.1:11434/api/version", timeout=20) as response:
        version = json.load(response)
    with urlopen("http://127.0.0.1:11434/api/tags", timeout=20) as response:
        model = next(m for m in json.load(response)["models"] if m["name"] == MODEL)
    assert model["digest"] == DIGEST
    request = Request(
        "http://127.0.0.1:11434/api/show",
        data=json.dumps({"model": MODEL}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=20) as response:
        details = json.load(response)
    return {"ollama": version, "model": model, "show": details}


def main():
    destination = EXP / "inputs.json"
    if destination.exists():
        raise FileExistsError("Frozen inputs already exist; do not overwrite them")
    start = time.perf_counter()
    preserved = check_originals()
    instructions = (EXP / "judge-instructions.txt").read_text()
    schema = json.loads((EXP / "response-schema.json").read_text())
    population = []
    by_task = {}
    for dataset, source in (("integer", "results/study.json"), ("application", "results/applications.json")):
        for original in json.loads((ROOT / source).read_text())["rows"]:
            row = dict(original)
            row["key"] = dataset + ":" + row["id"]
            row["cluster"] = dataset + ":" + row["task"]
            row["source"] = source
            if row["cluster"] not in by_task:
                by_task[row["cluster"]] = valid_executions(row)
            row["valid_examples"] = by_task[row["cluster"]]
            row["selected_evidence"], row["selected_probe"] = examples(row, row["valid_examples"])
            population.append(row)
    assert len(population) == 153 and len(by_task) == 18
    assert Counter(r["classification"] for r in population) == {"equivalent": 62, "changed": 91}
    calls = [
        {
            "id": hashlib.sha256(f"20261130|{row['key']}|{arm}".encode()).hexdigest(),
            "key": row["key"],
            "arm": arm,
            "prompt": prompt(row, arm, instructions),
        }
        for row in population
        for arm in ARMS
    ]
    calls.sort(key=lambda item: item["id"])
    metadata = fetch_metadata()
    output = {
        "schema": 1,
        "registration_commit": "655ad17bd964b8b84c2459b6729618ef46bd5eae",
        "source_hashes": {
            name: digest(ROOT / name)
            for name in [
                "results/study.json", "results/applications.json", "scripts/validate.py",
                "experiments/witness-review-v2/PROTOCOL.md",
                "experiments/witness-review-v2/judge-instructions.txt",
                "experiments/witness-review-v2/response-schema.json",
                "experiments/witness-review-v2/prepare.py",
            ]
        },
        "original_files_preserved": preserved,
        "generation_seconds": time.perf_counter() - start,
        "cli_version": subprocess.check_output(["codex", "--version"], text=True).strip(),
        "local_model": metadata,
        "response_schema": schema,
        "rows": population,
        "calls": calls,
    }
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(f"Frozen {len(population)} rows, {len(by_task)} clusters, {len(calls)} calls per judge; {preserved} originals preserved")


if __name__ == "__main__":
    main()
