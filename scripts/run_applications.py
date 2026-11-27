"""Apply the frozen witness checks to six simplified application policies."""

import hashlib
import json
import platform
from collections import Counter, defaultdict
from pathlib import Path

import z3
from contracts import OPERATORS, Contract, mutate
from run_study import checks
from validate import predicates

ROOT = Path(__file__).resolve().parents[1]
TASKS = [
    Contract(
        "inventory",
        "Inventory reservation",
        "Deduct the requested units without allowing negative stock.",
        ("stock", "request"),
        ("remaining",),
        "stock >= 0 and request >= 0 and request <= stock",
        "remaining == stock-request and remaining >= 0",
    ),
    Contract(
        "pagination",
        "Pagination window",
        "End at the requested limit or total length, and report the actual count.",
        ("offset", "limit", "total"),
        ("end", "count"),
        "offset >= 0 and limit >= 0 and total >= offset",
        "end == (offset+limit if offset+limit < total else total) and count == end-offset and count >= 0",
    ),
    Contract(
        "retry",
        "Capped retry delay",
        "Increase delay by attempt number, with a positive configurable cap.",
        ("attempt", "cap"),
        ("delay",),
        "attempt >= 0 and cap >= 1",
        "delay >= 1 and delay <= cap and delay == (attempt+1 if attempt+1 <= cap else cap)",
    ),
    Contract(
        "refund",
        "Refund accounting",
        "Add an allowed refund to the recorded balance in one state transition.",
        ("balance", "refund", "paid"),
        ("after",),
        "balance >= 0 and refund >= 0 and refund <= paid and paid >= 0",
        "after == balance+refund and after >= balance",
    ),
    Contract(
        "queue",
        "Bounded queue",
        "Accept as many incoming items as fit and update queue length exactly.",
        ("queued", "incoming", "capacity"),
        ("accepted", "after"),
        "queued >= 0 and incoming >= 0 and capacity >= queued",
        "accepted == (incoming if incoming <= capacity-queued else capacity-queued) and after == queued+accepted and after <= capacity",
    ),
    Contract(
        "discount",
        "Discounted charge",
        "Subtract a nonnegative discount that does not exceed the price.",
        ("price", "discount"),
        ("charged",),
        "price >= 0 and discount >= 0 and discount <= price",
        "charged == price-discount and charged >= 0",
    ),
]


def main():
    rows, skipped = [], []
    for task in TASKS:
        for operator, label in OPERATORS.items():
            pre, post, reason = mutate(task, operator)
            if reason:
                skipped.append({"task": task.id, "operator": operator, "reason": reason})
                continue
            classification, probes = checks(task, pre, post)
            row = {
                "id": f"{task.id}--{operator}",
                "task": task.id,
                "title": task.title,
                "requirement": task.requirement,
                "inputs": task.inputs,
                "outputs": task.outputs,
                "operator": operator,
                "operator_label": label,
                "reference_pre": task.pre,
                "reference_post": task.post,
                "pre": pre,
                "post": post,
                "classification": classification,
                "checks": probes,
            }
            for key in ["domain_loss", "domain_gain", "extra_behavior", "missing_behavior"]:
                if probes[key]["status"] == "sat":
                    assert predicates(row, probes[key]["witness"])[key]
            rows.append(row)
    groups = defaultdict(Counter)
    for r in rows:
        groups[r["task"]][r["classification"]] += 1
    replay = []
    for stock in range(13):
        for request in range(13):
            for remaining in range(13):
                values = {"stock": stock, "request": request, "remaining": remaining}
                original = (
                    stock >= 0
                    and 0 <= request <= stock
                    and remaining == stock - request
                    and remaining >= 0
                )
                weak = stock >= 0 and 0 <= request <= stock and remaining >= 0
                narrow = (
                    stock == 0
                    and 0 <= request <= stock
                    and remaining == stock - request
                    and remaining >= 0
                )
                replay.append(
                    {**values, "full": original, "missing-update": weak, "restricted-input": narrow}
                )
    summary = {
        "tasks": len(TASKS),
        "planned": len(TASKS) * len(OPERATORS),
        "evaluated": len(rows),
        "skipped": len(skipped),
        "classifications": dict(Counter(r["classification"] for r in rows)),
        "by_application": dict(groups),
        "unknown_queries": sum(
            c["status"] == "unknown" for r in rows for c in r["checks"].values()
        ),
        "verified_domain_behavior_witnesses": sum(
            c["status"] == "sat"
            for r in rows
            for k, c in r["checks"].items()
            if k in ["domain_loss", "domain_gain", "extra_behavior", "missing_behavior"]
        ),
    }
    output = {
        "date": "2026-11-28",
        "scope": "Six authored, simplified application-policy contracts; no production integration or model evaluation",
        "environment": {"python": platform.python_version(), "z3": z3.get_version_string()},
        "summary": summary,
        "source_hashes": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in [
                "APPLICATION_PROTOCOL.md",
                "scripts/run_applications.py",
                "scripts/contracts.py",
                "scripts/run_study.py",
            ]
        },
        "rows": rows,
        "skipped": skipped,
        "inventory_replay": replay,
    }
    (ROOT / "results/applications.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
