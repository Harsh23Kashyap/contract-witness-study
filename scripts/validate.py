"""Recompute aggregates and check the saved SMT decisions by finite enumeration."""

import ast
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def evaluate(source, assignment):
    def visit(n):
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            return assignment[n.id]
        if isinstance(n, ast.BoolOp):
            items = [visit(x) for x in n.values]
            return all(items) if isinstance(n.op, ast.And) else any(items)
        if isinstance(n, ast.UnaryOp):
            return not visit(n.operand) if isinstance(n.op, ast.Not) else -visit(n.operand)
        if isinstance(n, ast.IfExp):
            return visit(n.body if visit(n.test) else n.orelse)
        if isinstance(n, ast.BinOp):
            a, b = visit(n.left), visit(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.Mult):
                return a * b
            if isinstance(n.op, ast.Mod):
                return a % b
        if isinstance(n, ast.Compare):
            a, b, op = visit(n.left), visit(n.comparators[0]), n.ops[0]
            if isinstance(op, ast.Eq):
                return a == b
            if isinstance(op, ast.NotEq):
                return a != b
            if isinstance(op, ast.Gt):
                return a > b
            if isinstance(op, ast.GtE):
                return a >= b
            if isinstance(op, ast.Lt):
                return a < b
            if isinstance(op, ast.LtE):
                return a <= b
        raise ValueError(ast.dump(n))

    return visit(ast.parse(source, mode="eval").body)


def predicates(row, values):
    p = evaluate(row["reference_pre"], values)
    q = evaluate(row["reference_post"], values)
    mp = evaluate(row["pre"], values)
    mq = evaluate(row["post"], values)
    return {
        "domain_loss": p and not mp,
        "domain_gain": mp and not p,
        "extra_behavior": p and mp and mq and not q,
        "missing_behavior": p and mp and q and not mq,
    }


def validate(data):
    for name, expected in data["source_hashes"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    assert len({r["id"] for r in data["rows"]}) == len(data["rows"])
    assert (
        dict(Counter(r["classification"] for r in data["rows"]))
        == data["summary"]["classifications"]
    )
    witnessed, in_range, equivalent_checked = 0, 0, 0
    for row in data["rows"]:
        for name in ["domain_loss", "domain_gain", "extra_behavior", "missing_behavior"]:
            probe = row["checks"][name]
            if probe["status"] == "sat":
                assert predicates(row, probe["witness"])[name], (row["id"], name)
                witnessed += 1
        names = row["inputs"] + row["outputs"]
        found = set()
        for numbers in itertools.product(range(-2, 3), repeat=len(names)):
            values = dict(zip(names, numbers))
            for name, holds in predicates(row, values).items():
                if holds:
                    assert row["checks"][name]["status"] != "unsat", (row["id"], name, values)
                    found.add(name)
        in_range += bool(found)
        equivalent_checked += row["classification"] == "equivalent"
    return {
        "rows": len(data["rows"]),
        "behavior_and_domain_witnesses_checked": witnessed,
        "changed_rows_with_bounded_witness": in_range,
        "equivalent_rows_without_bounded_contradiction": equivalent_checked,
        "bounded_range": [-2, 2],
        "limits": "Finite enumeration corroborates decisions; no bounded witness is not a proof of equivalence.",
    }


if __name__ == "__main__":
    result = validate(json.loads((ROOT / "results/study.json").read_text()))
    (ROOT / "results/validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
