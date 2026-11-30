"""Recompute released decisions and intervals without local CLI diagnostics."""

import hashlib
import json
from pathlib import Path

from validate_inputs import validate as validate_evidence
from validate_results import ARMS, assert_summary, measurements, paired, verify_record

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    public = json.loads((EXP / "public-audit.json").read_text())
    summary = json.loads((EXP / "analysis-summary.json").read_text())
    inputs = json.loads((EXP / "inputs.json").read_text())
    assert public["schema"] == "witness-review-public-audit/v1"
    assert public["inputs_sha256"] == summary["inputs_sha256"] == sha(EXP / "inputs.json")
    assert public["summary_sha256"] == sha(EXP / "analysis-summary.json")
    assert summary["analysis_sha256"] == sha(EXP / "analyze.py")
    seal = json.loads((EXP / "baseline-seal.json").read_text())
    for name, expected in {**seal["files"], **inputs["source_hashes"]}.items():
        assert sha(ROOT / name) == expected, name
    validate_evidence(inputs)
    calls = {c["id"]: c for c in inputs["calls"]}
    coverage = {}
    for name, provider in public["providers"].items():
        outcomes, seen = {}, set()
        result = summary["providers"][name]
        assert result["state"] == provider["state"]
        assert result["manifest_sha256"] == provider["original_manifest_sha256"]
        assert result["decisions_sha256"] == provider["original_decisions_sha256"]
        if name == "local_replication":
            assert provider["manifest"]["model_digest"] == inputs["local_model"]["model"]["digest"]
        for record in provider["decisions"]:
            call_id = record["call_id"]
            assert call_id not in seen
            seen.add(call_id)
            raw = provider["responses"][call_id]
            encoded = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
            assert hashlib.sha256(encoded).hexdigest() == record["public_response_sha256"]
            call = calls[call_id]
            outcomes[(record["key"], record["arm"])] = verify_record(record, raw, call)
            if name == "local_replication":
                assert raw["request"]["messages"] == [{"role": "user", "content": call["prompt"]}]
                assert raw["request"]["format"] == inputs["response_schema"]
                assert raw["request"]["options"] == {
                    "temperature": 0,
                    "seed": 20261130,
                    "num_ctx": 8192,
                    "num_predict": 256,
                }
                assert raw["response"]["model"] == "qwen2.5-coder:14b-instruct"
                assert raw["response"]["done"]
        assert seen == set(provider["responses"])
        assert len(seen) == provider["state"]["recorded"]
        complete = provider["state"]["status"] == "complete" and len(seen) == 459
        assert result["complete"] == complete
        for arm in ARMS:
            assert_summary(result["arms"][arm], measurements(inputs["rows"], outcomes, arm))
            responses = [r for r in provider["responses"].values() if r["arm"] == arm]
            times = sorted(r["wall_seconds"] for r in responses)
            middle = len(times) // 2
            median = (
                (times[middle] if len(times) % 2 else (times[middle - 1] + times[middle]) / 2)
                if times
                else None
            )
            usage = [u for r in responses for u in r.get("usage", [])]
            local_usage = [r["response"] for r in responses if "response" in r]
            assert_summary(
                result["costs"][arm],
                {
                    "recorded_calls": len(responses),
                    "wall_seconds": sum(r["wall_seconds"] for r in responses),
                    "median_request_seconds": median,
                    "input_tokens_reported": sum(u.get("input_tokens", 0) for u in usage)
                    + sum(u.get("prompt_eval_count", 0) for u in local_usage),
                    "output_tokens_reported": sum(u.get("output_tokens", 0) for u in usage)
                    + sum(u.get("eval_count", 0) for u in local_usage),
                    "calls_with_reported_usage": len(usage) + len(local_usage),
                },
            )
        for label, left, right in (
            ("selected_vs_valid", "selected_evidence", "valid_examples"),
            ("selected_vs_formulas", "selected_evidence", "formulas"),
            ("valid_vs_formulas", "valid_examples", "formulas"),
        ):
            assert_summary(
                result["comparisons"][label], paired(inputs["rows"], outcomes, left, right)
            )
        assert result["favorable_criterion_met"] == (
            complete and result["comparisons"]["selected_vs_valid"]["cluster_bootstrap_95"][0] > 0
        )
        coverage[name] = {"recorded": len(seen), "complete": complete}
    assert not coverage["registered_primary"]["complete"]
    assert not coverage["amended_primary"]["complete"]
    print(
        json.dumps(
            {
                "status": "PASS",
                "cases": 153,
                "clusters": 18,
                "preserved_files": len(seal["files"]),
                "providers": coverage,
                "limit": "Public fields validated. Omitted private CLI diagnostics and context inventory cannot be rehashed from this release.",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
