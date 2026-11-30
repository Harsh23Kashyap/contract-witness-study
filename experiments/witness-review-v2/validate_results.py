"""Reparse raw decisions and independently check the complete analysis."""

import hashlib
import json
import math
import random
from collections import Counter
from copy import deepcopy
from pathlib import Path

from validate_inputs import validate as validate_evidence

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
ARMS = ("formulas", "valid_examples", "selected_evidence")
PROVIDERS = {
    "registered_primary": "runs/01/primary",
    "amended_primary": "runs/02/primary",
    "local_replication": "runs/01/local",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_final(raw):
    if raw.get("fatal"):
        return None
    try:
        value = json.loads(raw.get("final"))
    except (ValueError, TypeError):
        return None
    if not isinstance(value, dict) or sorted(value) != ["explanation", "verdict"]:
        return None
    if (
        value["verdict"] not in ("equivalent", "changed", "uncertain")
        or not isinstance(value["explanation"], str)
        or len(value["explanation"]) > 300
    ):
        return None
    return value


def verify_record(record, raw, call):
    assert (record["call_id"], record["key"], record["arm"]) == (
        call["id"],
        call["key"],
        call["arm"],
    )
    assert (raw["call_id"], raw["key"], raw["arm"]) == (call["id"], call["key"], call["arm"])
    parsed = parse_final(raw)
    assert record["parsed"] == parsed
    assert record["valid"] == (parsed is not None)
    assert math.isclose(record["wall_seconds"], raw["wall_seconds"], rel_tol=0, abs_tol=1e-12)
    return parsed["verdict"] if parsed else None


def measurements(rows, outcomes, arm):
    totals = Counter(equivalent=0, changed=0)
    hits = Counter(equivalent=0, changed=0)
    result = Counter(
        planned=len(rows),
        recorded=0,
        valid=0,
        missing=0,
        invalid=0,
        uncertain=0,
        correct=0,
        wrong_equivalence=0,
        wrong_change=0,
    )
    for row in rows:
        key = (row["key"], arm)
        present = key in outcomes
        answer = outcomes.get(key)
        gold = row["classification"]
        totals[gold] += 1
        hits[gold] += answer == gold
        result["recorded"] += present
        result["valid"] += answer is not None
        result["missing"] += not present
        result["invalid"] += present and answer is None
        result["uncertain"] += answer == "uncertain"
        result["correct"] += answer == gold
        result["wrong_equivalence"] += gold == "changed" and answer == "equivalent"
        result["wrong_change"] += gold == "equivalent" and answer == "changed"
    return {
        **result,
        "equivalent_total": totals["equivalent"],
        "equivalent_correct": hits["equivalent"],
        "changed_total": totals["changed"],
        "changed_correct": hits["changed"],
        "accuracy": result["correct"] / len(rows),
        "balanced_accuracy": 0.5
        * (hits["equivalent"] / totals["equivalent"] + hits["changed"] / totals["changed"]),
    }


def percentile(values, p):
    values = sorted(values)
    position = p * (len(values) - 1)
    lo = math.floor(position)
    hi = math.ceil(position)
    return values[lo] * (hi - position) + values[hi] * (position - lo) if hi != lo else values[lo]


def paired(rows, outcomes, left, right):
    groups = sorted({r["cluster"] for r in rows})
    table = []
    fixes = regressions = ties = 0
    for row in rows:
        a = outcomes.get((row["key"], left)) == row["classification"]
        b = outcomes.get((row["key"], right)) == row["classification"]
        fixes += a and not b
        regressions += b and not a
        ties += a == b
    for group in groups:
        subset = [r for r in rows if r["cluster"] == group]
        a, b = measurements(subset, outcomes, left), measurements(subset, outcomes, right)
        table.append(
            (
                a["equivalent_correct"] - b["equivalent_correct"],
                a["equivalent_total"],
                a["changed_correct"] - b["changed_correct"],
                a["changed_total"],
            )
        )
    randomizer = random.Random(20261130)
    values = []
    for _ in range(5000):
        drawn = randomizer.choices(range(len(groups)), k=len(groups))
        sums = [sum(table[index][column] for index in drawn) for column in range(4)]
        values.append(0.5 * (sums[0] / sums[1] + sums[2] / sums[3]))
    delta = (
        measurements(rows, outcomes, left)["balanced_accuracy"]
        - measurements(rows, outcomes, right)["balanced_accuracy"]
    )
    return {
        "fixes": fixes,
        "regressions": regressions,
        "ties": ties,
        "balanced_accuracy_difference": delta,
        "cluster_bootstrap_95": [percentile(values, 0.025), percentile(values, 0.975)],
    }


def assert_summary(actual, expected):
    for key, value in expected.items():
        if isinstance(value, list):
            assert len(actual[key]) == len(value)
            assert all(
                math.isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(actual[key], value)
            ), key
        elif isinstance(value, float):
            assert math.isclose(actual[key], value, rel_tol=0, abs_tol=1e-12), key
        else:
            assert actual[key] == value, (key, actual[key], value)


def main():
    inputs = json.loads((EXP / "inputs.json").read_text())
    summary = json.loads((EXP / "analysis-summary.json").read_text())
    validate_evidence(inputs)
    seal = json.loads((EXP / "baseline-seal.json").read_text())
    for name, expected in {**seal["files"], **inputs["source_hashes"]}.items():
        assert sha(ROOT / name) == expected, name
    assert summary["inputs_sha256"] == sha(EXP / "inputs.json")
    assert summary["analysis_sha256"] == sha(EXP / "analyze.py")
    calls = {c["id"]: c for c in inputs["calls"]}
    task_examples = {}
    for row in inputs["rows"]:
        specification = (row["reference_pre"], row["reference_post"], row["valid_examples"])
        if row["cluster"] in task_examples:
            assert specification == task_examples[row["cluster"]]
        task_examples[row["cluster"]] = specification
    evidence = {}
    sample_record = None
    for name, relative in PROVIDERS.items():
        directory = EXP / relative
        state = json.loads((directory / "state.json").read_text())
        manifest = json.loads((directory / "manifest.json").read_text())
        if "hashes" in manifest:
            for filename, expected in manifest["hashes"].items():
                assert sha(EXP / filename) == expected, filename
        else:
            assert manifest["inputs_sha256"] == sha(EXP / "inputs.json")
            assert manifest["run_source_sha256"] == sha(EXP / "run.py")
        if name == "local_replication":
            assert manifest["model_digest"] == inputs["local_model"]["model"]["digest"]
        outcomes = {}
        seen = set()
        for line in (directory / "decisions.jsonl").read_text().splitlines():
            record = json.loads(line)
            assert record["call_id"] not in seen
            seen.add(record["call_id"])
            raw_path = directory / "responses" / (record["call_id"] + ".json")
            assert sha(raw_path) == record["raw_sha256"]
            raw = json.loads(raw_path.read_text())
            call = calls[record["call_id"]]
            answer = verify_record(record, raw, call)
            outcomes[(record["key"], record["arm"])] = answer
            if sample_record is None and answer is not None:
                sample_record = (record, raw, call)
            if name == "local_replication":
                assert raw["request"]["messages"] == [{"role": "user", "content": call["prompt"]}]
                assert raw["request"]["model"] == "qwen2.5-coder:14b-instruct"
                assert raw["request"]["options"] == {
                    "temperature": 0,
                    "seed": 20261130,
                    "num_ctx": 8192,
                    "num_predict": 256,
                }
                assert raw["request"]["format"] == inputs["response_schema"]
                assert not raw.get("tool_items")
                assert raw["response"]["model"] == "qwen2.5-coder:14b-instruct"
                assert raw["response"].get("done")
                assert 0 < raw["response"]["prompt_eval_count"] < 8192
        assert len(seen) == state["recorded"]
        completed = state["status"] == "complete" and len(seen) == 459
        provider = summary["providers"][name]
        assert provider["complete"] == completed
        assert provider["manifest_sha256"] == sha(directory / "manifest.json")
        assert provider["decisions_sha256"] == sha(directory / "decisions.jsonl")
        for arm in ARMS:
            assert_summary(provider["arms"][arm], measurements(inputs["rows"], outcomes, arm))
        for label, left, right in (
            ("selected_vs_valid", "selected_evidence", "valid_examples"),
            ("selected_vs_formulas", "selected_evidence", "formulas"),
            ("valid_vs_formulas", "valid_examples", "formulas"),
        ):
            expected = paired(inputs["rows"], outcomes, left, right)
            assert_summary(provider["comparisons"][label], expected)
        assert provider["favorable_criterion_met"] == (
            completed
            and provider["comparisons"]["selected_vs_valid"]["cluster_bootstrap_95"][0] > 0
        )
        evidence[name] = {
            "recorded": len(seen),
            "valid": sum(v is not None for v in outcomes.values()),
            "complete": completed,
        }
    assert (
        not evidence["registered_primary"]["complete"]
        and not evidence["amended_primary"]["complete"]
    )
    rejected = []
    record, raw, call = sample_record
    for mutation in ("bad_verdict", "call_membership"):
        bad = deepcopy(record)
        if mutation == "bad_verdict":
            bad["parsed"]["verdict"] = (
                "changed" if bad["parsed"]["verdict"] != "changed" else "equivalent"
            )
        else:
            bad["call_id"] = "unknown"
        try:
            verify_record(bad, raw, call)
        except AssertionError:
            rejected.append(mutation)
        else:
            raise AssertionError("Accepted corrupted " + mutation)
    try:
        assert_summary({"balanced_accuracy": 0.2}, {"balanced_accuracy": 0.3})
    except AssertionError:
        rejected.append("summary_metric")
    else:
        raise AssertionError("Accepted corrupted summary")
    report = {
        "status": "PASS",
        "cases": 153,
        "clusters": 18,
        "original_files_preserved": len(seal["files"]),
        "providers": evidence,
        "corruptions_rejected": rejected,
        "summary_sha256": sha(EXP / "analysis-summary.json"),
        "validator_sha256": sha(Path(__file__)),
        "limits": "Recomputes evidence truth, raw verdict parsing, membership, metrics and paired cluster intervals. Does not establish natural-language intent, model-weight transparency, human utility or a complete primary comparison.",
    }
    (EXP / "independent-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
