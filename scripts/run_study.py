"""Check domain and behavior differences and save independently checkable witnesses."""

import hashlib
import json
import platform
import time
from collections import Counter, defaultdict
from pathlib import Path

import z3
from contracts import OPERATORS, TASKS, expression, mutate

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 5000


def query(formula, values):
    formula = z3.BoolVal(formula) if isinstance(formula, bool) else formula
    solver = z3.Solver()
    solver.set(timeout=TIMEOUT, random_seed=0)
    solver.add(formula)
    start = time.perf_counter()
    status = str(solver.check())
    result = {"status": status, "milliseconds": round((time.perf_counter() - start) * 1000, 3)}
    if status == "sat":
        model = solver.model()
        result["witness"] = {
            k: model.eval(v, model_completion=True).as_long() for k, v in values.items()
        }
        substitutions = [(v, z3.IntVal(result["witness"][k])) for k, v in values.items()]
        # Ground substitution checks the recorded assignment, not just the solver's model object.
        ground = z3.substitute(formula, *substitutions)
        verifier = z3.Solver()
        verifier.set(timeout=TIMEOUT)
        verifier.add(z3.Not(ground))
        result["witness_verified"] = verifier.check() == z3.unsat
        assert result["witness_verified"]
    if status == "unknown":
        result["reason"] = solver.reason_unknown()
    return result


def checks(task, pre, post):
    values = {k: z3.Int(k) for k in task.inputs + task.outputs}
    p, q = expression(task.pre, values), expression(task.post, values)
    mp, mq = expression(pre, values), expression(post, values)
    shared = z3.And(p, mp)
    probes = {
        "domain_loss": z3.And(p, z3.Not(mp)),
        "domain_gain": z3.And(mp, z3.Not(p)),
        "extra_behavior": z3.And(shared, mq, z3.Not(q)),
        "missing_behavior": z3.And(shared, q, z3.Not(mq)),
    }
    result = {name: query(formula, values) for name, formula in probes.items()}
    outputs = [values[k] for k in task.outputs]
    result["domain_satisfiable"] = query(mp, values)
    result["outputless_input"] = query(
        z3.And(mp, z3.ForAll(outputs, z3.Not(mq))), {k: values[k] for k in task.inputs}
    )
    statuses = [result[k]["status"] for k in probes]
    state = (
        "changed"
        if "sat" in statuses
        else ("equivalent" if set(statuses) == {"unsat"} else "unresolved")
    )
    return state, result


def main():
    start = time.perf_counter()
    rows, skipped = [], []
    for task in TASKS:
        for operator, label in OPERATORS.items():
            pre, post, reason = mutate(task, operator)
            if reason:
                skipped.append({"task": task.id, "operator": operator, "reason": reason})
                continue
            state, probes = checks(task, pre, post)
            rows.append(
                {
                    "id": f"{task.id}--{operator}",
                    "task": task.id,
                    "title": task.title,
                    "requirement": task.requirement,
                    "inputs": task.inputs,
                    "outputs": task.outputs,
                    "operator": operator,
                    "operator_label": label,
                    "pre": pre,
                    "post": post,
                    "reference_pre": task.pre,
                    "reference_post": task.post,
                    "classification": state,
                    "checks": probes,
                }
            )
            print(f"{task.id:24s} {operator:20s} {state}", flush=True)
    by_operator = defaultdict(Counter)
    for row in rows:
        by_operator[row["operator"]][row["classification"]] += 1
    changed = [r for r in rows if r["classification"] == "changed"]
    domain_only = [
        r
        for r in changed
        if any(r["checks"][k]["status"] == "sat" for k in ["domain_loss", "domain_gain"])
        and all(r["checks"][k]["status"] == "unsat" for k in ["extra_behavior", "missing_behavior"])
    ]
    summary = {
        "tasks": len(TASKS),
        "planned": len(TASKS) * len(OPERATORS),
        "evaluated": len(rows),
        "skipped": len(skipped),
        "classifications": dict(Counter(r["classification"] for r in rows)),
        "by_operator": dict(by_operator),
        "domain_only_changes": len(domain_only),
        "unresolved_queries": sum(
            c["status"] == "unknown" for r in rows for c in r["checks"].values()
        ),
        "outputless_candidates": sum(
            r["checks"]["outputless_input"]["status"] == "sat" for r in rows
        ),
        "sat_witnesses": sum(c["status"] == "sat" for r in rows for c in r["checks"].values()),
    }
    hashes = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [
            ROOT / "PROTOCOL.md",
            ROOT / "scripts/contracts.py",
            ROOT / "scripts/run_study.py",
        ]
    }
    data = {
        "study": "Contract Witness",
        "date": "2026-11-28",
        "provenance": "Fresh local Z3 checks on authored integer fixtures; no model calls or upstream benchmark rows",
        "environment": {
            "python": platform.python_version(),
            "z3": z3.get_version_string(),
            "platform": platform.platform(),
            "timeout_ms": TIMEOUT,
        },
        "source_hashes": hashes,
        "elapsed_seconds": round(time.perf_counter() - start, 3),
        "summary": summary,
        "skipped": skipped,
        "rows": rows,
    }
    (ROOT / "results/study.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
