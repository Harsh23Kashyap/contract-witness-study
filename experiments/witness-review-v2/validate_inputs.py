"""Independently verify frozen evidence, source membership and prompt isolation."""

import ast
import hashlib
import json
import operator
from copy import deepcopy
from pathlib import Path

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]


def truth(source, values):
    binary = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Mod: operator.mod,
    }
    compare = {
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
    }

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
            return node.value
        if isinstance(node, ast.Name):
            return values[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            return binary[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.BoolOp):
            parts = [visit(item) for item in node.values]
            return all(parts) if isinstance(node.op, ast.And) else any(parts)
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            return compare[type(node.ops[0])](visit(node.left), visit(node.comparators[0]))
        if isinstance(node, ast.UnaryOp):
            return (
                operator.not_(visit(node.operand))
                if isinstance(node.op, ast.Not)
                else -visit(node.operand)
            )
        if isinstance(node, ast.IfExp):
            return visit(node.body) if visit(node.test) else visit(node.orelse)
        raise ValueError(ast.dump(node))

    return bool(visit(ast.parse(source, mode="eval").body))


def validate(data):
    sources = {}
    for dataset, source in (
        ("integer", "results/study.json"),
        ("application", "results/applications.json"),
    ):
        for row in json.loads((ROOT / source).read_text())["rows"]:
            sources[dataset + ":" + row["id"]] = row
    assert {r["key"] for r in data["rows"]} == set(sources) and len(data["rows"]) == 153
    assert len({r["cluster"] for r in data["rows"]}) == 18
    instructions = (EXP / "judge-instructions.txt").read_text()
    rows = {r["key"]: r for r in data["rows"]}
    for key, row in rows.items():
        for field, value in sources[key].items():
            assert row[field] == value, (key, field)
        positives = row["valid_examples"]
        assert len(positives) == 2 and positives[0] != positives[1]
        for item in positives:
            assert set(item) == set(row["inputs"] + row["outputs"])
            assert truth(row["reference_pre"], item) and truth(row["reference_post"], item)
        selected = row["selected_evidence"]
        assert len(selected) == 2 and selected[0] != selected[1]
        if row["classification"] == "equivalent":
            assert selected == positives and row["selected_probe"] is None
        else:
            item = selected[0]
            p, q = truth(row["reference_pre"], item), truth(row["reference_post"], item)
            cp, cq = truth(row["pre"], item), truth(row["post"], item)
            checks = {
                "domain_loss": p and not cp,
                "domain_gain": cp and not p,
                "extra_behavior": p and cp and cq and not q,
                "missing_behavior": p and cp and q and not cq,
            }
            assert checks[row["selected_probe"]], key
            first_probe = next(
                name
                for name in ("domain_loss", "domain_gain", "extra_behavior", "missing_behavior")
                if row["checks"][name]["status"] == "sat"
            )
            assert row["selected_probe"] == first_probe
            assert item == row["checks"][first_probe]["witness"]
            assert selected[1] in positives
    seen = set()
    assert [c["id"] for c in data["calls"]] == sorted(c["id"] for c in data["calls"])
    for call in data["calls"]:
        row = rows[call["key"]]
        arm = call["arm"]
        assert arm in ("formulas", "valid_examples", "selected_evidence")
        assert call["id"] == hashlib.sha256(f"20261130|{call['key']}|{arm}".encode()).hexdigest()
        assert (call["key"], arm) not in seen
        seen.add((call["key"], arm))
        prefix, body = call["prompt"].split("\n\nContracts to compare:\n", 1)
        assert prefix == instructions
        visible = json.loads(body)
        expected = {
            "description": row["requirement"],
            "inputs": row["inputs"],
            "outputs": row["outputs"],
            "reference": {
                "precondition": row["reference_pre"],
                "postcondition": row["reference_post"],
            },
            "candidate": {"precondition": row["pre"], "postcondition": row["post"]},
        }
        if arm != "formulas":
            expected["execution_examples"] = row[arm]
        assert visible == expected
    assert len(seen) == 459


def main():
    data = json.loads((EXP / "inputs.json").read_text())
    for name, expected in data["source_hashes"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    validate(data)
    rejected = []
    for kind in ("membership", "evidence_assignment", "gold_label"):
        bad = deepcopy(data)
        if kind == "membership":
            bad["rows"][0]["key"] = "unknown"
        elif kind == "evidence_assignment":
            bad["rows"][0]["valid_examples"][0][bad["rows"][0]["outputs"][0]] = 999999
        else:
            bad["rows"][0]["classification"] = "changed"
        try:
            validate(bad)
        except (AssertionError, KeyError):
            rejected.append(kind)
        else:
            raise AssertionError(f"Accepted corrupt {kind}")
    report = {
        "status": "PASS",
        "cases": 153,
        "clusters": 18,
        "calls": 459,
        "corruptions_rejected": rejected,
        "inputs_sha256": hashlib.sha256((EXP / "inputs.json").read_bytes()).hexdigest(),
        "validator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "limits": "Independently verifies saved evidence truth and prompt membership; does not prove that English descriptions match the reference formulas.",
    }
    (EXP / "input-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
