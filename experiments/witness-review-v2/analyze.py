"""Summarize every planned decision, retaining incomplete primary attempts."""

import hashlib
import json
import random
import statistics
from collections import Counter
from pathlib import Path

EXP = Path(__file__).resolve().parent
ARMS = ("formulas", "valid_examples", "selected_evidence")
SOURCES = {
    "registered_primary": ("runs/01/primary", "gpt-6.1-sol"),
    "amended_primary": ("runs/02/primary", "gpt-6-astra"),
    "local_replication": ("runs/01/local", "qwen2.5-coder:14b-instruct"),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantile(values, fraction):
    ordered = sorted(values)
    point = (len(ordered) - 1) * fraction
    index = int(point)
    return ordered[index] + (ordered[min(index + 1, len(ordered) - 1)] - ordered[index]) * (
        point - index
    )


def score(rows, records, arm):
    counts = Counter()
    for row in rows:
        record = records.get((row["key"], arm))
        decision = record["parsed"]["verdict"] if record and record["valid"] else None
        counts["planned"] += 1
        counts["recorded"] += bool(record)
        counts["valid"] += decision is not None
        counts["missing"] += record is None
        counts["invalid"] += bool(record and decision is None)
        counts["uncertain"] += decision == "uncertain"
        counts["correct"] += decision == row["classification"]
        gold = row["classification"]
        counts[gold + "_total"] += 1
        counts[gold + "_correct"] += decision == gold
        counts["wrong_equivalence"] += gold == "changed" and decision == "equivalent"
        counts["wrong_change"] += gold == "equivalent" and decision == "changed"
    return {
        **dict(counts),
        "accuracy": counts["correct"] / counts["planned"],
        "balanced_accuracy": (
            counts["equivalent_correct"] / counts["equivalent_total"]
            + counts["changed_correct"] / counts["changed_total"]
        )
        / 2,
    }


def contrast(rows, records, left, right):
    fixes = losses = ties = 0
    for row in rows:
        values = []
        for arm in (left, right):
            record = records.get((row["key"], arm))
            values.append(
                bool(
                    record
                    and record["valid"]
                    and record["parsed"]["verdict"] == row["classification"]
                )
            )
        fixes += values == [True, False]
        losses += values == [False, True]
        ties += values[0] == values[1]
    clusters = sorted({row["cluster"] for row in rows})
    matrix = {}
    for cluster in clusters:
        group = [row for row in rows if row["cluster"] == cluster]
        matrix[cluster] = [score(group, records, arm) for arm in (left, right)]
    rng = random.Random(20261130)
    draws = []
    for _ in range(5000):
        sample = rng.choices(clusters, k=len(clusters))
        results = []
        for index in (0, 1):
            eq_ok = sum(matrix[key][index]["equivalent_correct"] for key in sample)
            eq_n = sum(matrix[key][index]["equivalent_total"] for key in sample)
            ch_ok = sum(matrix[key][index]["changed_correct"] for key in sample)
            ch_n = sum(matrix[key][index]["changed_total"] for key in sample)
            results.append((eq_ok / eq_n + ch_ok / ch_n) / 2)
        draws.append(results[0] - results[1])
    return {
        "left": left,
        "right": right,
        "fixes": fixes,
        "regressions": losses,
        "ties": ties,
        "balanced_accuracy_difference": score(rows, records, left)["balanced_accuracy"]
        - score(rows, records, right)["balanced_accuracy"],
        "cluster_bootstrap_95": [quantile(draws, 0.025), quantile(draws, 0.975)],
        "resamples": 5000,
        "seed": 20261130,
        "clusters": len(clusters),
    }


def load(directory, expected_calls):
    state_path = directory / "state.json"
    if not state_path.exists():
        raise RuntimeError(f"Collection is not terminal: {directory}")
    state = json.loads(state_path.read_text())
    records = {}
    raw_items = []
    for line in (directory / "decisions.jsonl").read_text().splitlines():
        record = json.loads(line)
        call = expected_calls[record["call_id"]]
        assert (call["key"], call["arm"]) == (record["key"], record["arm"])
        assert (record["key"], record["arm"]) not in records
        raw_path = directory / "responses" / (record["call_id"] + ".json")
        assert sha(raw_path) == record["raw_sha256"]
        records[(record["key"], record["arm"])] = record
        raw_items.append(json.loads(raw_path.read_text()))
    assert state["recorded"] == len(records)
    return state, records, raw_items


def main():
    inputs = json.loads((EXP / "inputs.json").read_text())
    rows = inputs["rows"]
    expected = {call["id"]: call for call in inputs["calls"]}
    # Do not inspect or score an interim local run.
    for source, _ in SOURCES.values():
        if not (EXP / source / "state.json").exists():
            raise RuntimeError("Wait for all collection handles to reach a recorded terminal state")
    providers = {}
    for name, (source, model) in SOURCES.items():
        directory = EXP / source
        state, records, raws = load(directory, expected)
        arms = {arm: score(rows, records, arm) for arm in ARMS}
        comparisons = {
            "selected_vs_valid": contrast(rows, records, "selected_evidence", "valid_examples"),
            "selected_vs_formulas": contrast(rows, records, "selected_evidence", "formulas"),
            "valid_vs_formulas": contrast(rows, records, "valid_examples", "formulas"),
        }
        completed = state["status"] == "complete" and len(records) == len(expected)
        costs = {}
        for arm in ARMS:
            selected = [item for item in raws if item["arm"] == arm]
            durations = [item["wall_seconds"] for item in selected]
            usage = [u for item in selected for u in item.get("usage", [])]
            local_usage = [item["response"] for item in selected if "response" in item]
            costs[arm] = {
                "recorded_calls": len(selected),
                "wall_seconds": sum(durations),
                "median_request_seconds": statistics.median(durations) if durations else None,
                "input_tokens_reported": sum(u.get("input_tokens", 0) for u in usage)
                + sum(u.get("prompt_eval_count", 0) for u in local_usage),
                "output_tokens_reported": sum(u.get("output_tokens", 0) for u in usage)
                + sum(u.get("eval_count", 0) for u in local_usage),
                "calls_with_reported_usage": len(usage) + len(local_usage),
                "failed_call_cost_note": "Unreported usage is unknown, not proven zero; wall time includes failures and client overhead.",
            }
        providers[name] = {
            "model": model,
            "attempt": source,
            "state": state,
            "complete": completed,
            "arms": arms,
            "comparisons": comparisons,
            "favorable_criterion_met": completed
            and comparisons["selected_vs_valid"]["cluster_bootstrap_95"][0] > 0,
            "costs": costs,
            "manifest_sha256": sha(directory / "manifest.json"),
            "decisions_sha256": sha(directory / "decisions.jsonl"),
        }
    report = {
        "status": "Primary comparisons incomplete; local replication reported separately",
        "population": {
            "cases": 153,
            "base_tasks": 18,
            "equivalent": 62,
            "changed": 91,
            "scope": "Existing inspected authored fixtures; no held-out task or human-utility claim",
        },
        "inputs_sha256": sha(EXP / "inputs.json"),
        "analysis_sha256": sha(Path(__file__)),
        "preparation_wall_seconds": inputs["generation_seconds"],
        "providers": providers,
        "oracle_control": "The four-query formal checker is the label source. All 153 domain/behavior decisions resolved. A model cannot improve that exact oracle on its own labels.",
        "limits": [
            "Incomplete primary cannot establish the registered primary effect",
            "Quantized local model and authored task mix do not establish frontier or real-world performance",
            "Cluster intervals do not address shared cross-task templates, reference errors or pretraining exposure",
            "Tokens and latency are computational cost, not human review effort",
        ],
    }
    output = EXP / "analysis-summary.json"
    if output.exists():
        raise FileExistsError(
            "Preserve the first analysis; use an explicitly named revision if necessary"
        )
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                name: {
                    "complete": item["complete"],
                    "valid": sum(a["valid"] for a in item["arms"].values()),
                    "balanced_accuracy": {
                        arm: r["balanced_accuracy"] for arm, r in item["arms"].items()
                    },
                    "selected_vs_valid": item["comparisons"]["selected_vs_valid"],
                }
                for name, item in providers.items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
