"""Export fixed contract ASTs and independently evaluated execution fixtures."""

import ast
import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/witness-review-v2"
sys.path.insert(0, str(ROOT / "scripts"))
from validate import evaluate  # noqa: E402 — local study interpreter


def tree(source):
    binary = {ast.Add: "add", ast.Sub: "subtract", ast.Mult: "multiply", ast.Mod: "modulo"}
    comparisons = {
        ast.Eq: "equal",
        ast.NotEq: "not_equal",
        ast.Lt: "less",
        ast.LtE: "less_equal",
        ast.Gt: "greater",
        ast.GtE: "greater_equal",
    }

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return ["boolean", node.value]
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return ["integer", str(node.value)]
        if isinstance(node, ast.Name):
            return ["variable", node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            return [binary[type(node.op)], visit(node.left), visit(node.right)]
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            return [comparisons[type(node.ops[0])], visit(node.left), visit(node.comparators[0])]
        if isinstance(node, ast.BoolOp):
            return ["and" if isinstance(node.op, ast.And) else "or", *map(visit, node.values)]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Not, ast.USub)):
            return ["not" if isinstance(node.op, ast.Not) else "negative", visit(node.operand)]
        if isinstance(node, ast.IfExp):
            return ["if", visit(node.test), visit(node.body), visit(node.orelse)]
        raise ValueError(f"Unsupported expression: {ast.dump(node)}")

    return visit(ast.parse(source, mode="eval").body)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stringify(values):
    return {name: str(value) for name, value in values.items()}


def model_results():
    path = EXP / "analysis-summary.json"
    if not path.exists():
        return "", "Collection in progress; no evaluated replication result yet."
    validation = json.loads((EXP / "independent-validation.json").read_text())
    assert validation["status"] == "PASS" and validation["summary_sha256"] == sha(path)
    summary = json.loads(path.read_text())
    local = summary["providers"]["local_replication"]
    if not local["complete"]:
        return (
            "<p>The local replication also stopped before completing its planned comparison. "
            "No complete model comparison is established. The review inspector uses preserved solver evidence.</p>"
            '<p><a href="./downloads/witness-review-findings.md">Execution findings</a> · '
            '<a href="./downloads/witness-review-summary.json">All attempts and coverage</a></p>',
            "Local replication incomplete; no complete model effect is established.",
        )
    labels = {
        "formulas": "Formulas only",
        "valid_examples": "Two valid executions",
        "selected_evidence": "Selected evidence",
    }
    rows = ""
    costs = ""
    for arm, label in labels.items():
        score, cost = local["arms"][arm], local["costs"][arm]
        rows += (
            f'<tr><th scope="row">{label}</th><td>{score["balanced_accuracy"]:.1%}</td>'
            f"<td>{score['equivalent_correct']} / 62</td><td>{score['changed_correct']} / 91</td>"
            f"<td>{score['wrong_equivalence']} / 91</td>"
            f"<td>{score['uncertain']}</td>"
            f"<td>{score['invalid']} / {score['missing']}</td></tr>"
        )
        costs += (
            f'<tr><th scope="row">{label}</th><td>{cost["input_tokens_reported"]:,}</td>'
            f"<td>{cost['output_tokens_reported']:,}</td><td>{cost['wall_seconds']:.1f} s</td></tr>"
        )
    contrast = local["comparisons"]["selected_vs_valid"]
    low, high = contrast["cluster_bootstrap_95"]
    difference = contrast["balanced_accuracy_difference"] * 100
    result = (
        "<h3>Local replication · Qwen2.5-Coder 14B, Q4_K_M</h3>"
        "<p>459 planned judgments completed on 153 previously inspected authored comparisons. "
        "Balanced accuracy averages the two class recalls. Uncertain, invalid and missing decisions count as incorrect.</p>"
        '<div class="policy-table-scroll" role="region" aria-label="Local replication results" tabindex="0">'
        '<table class="policy-truth"><caption>Secondary replication; not a completed primary comparison</caption>'
        '<thead><tr><th scope="col">Evidence arm</th><th scope="col">Balanced accuracy</th>'
        '<th scope="col">Equivalent correct</th><th scope="col">Changed correct</th>'
        '<th scope="col">Wrong equivalence</th><th scope="col">Uncertain</th><th scope="col">Invalid / missing</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>"
        f"<p>Selected evidence minus valid examples: {difference:+.2f} percentage points; "
        f"95% task-cluster interval {low * 100:+.2f} to {high * 100:+.2f} points "
        f"(18 clusters, 5,000 resamples). It fixes {contrast['fixes']} {'decision' if contrast['fixes'] == 1 else 'decisions'} and loses "
        f"{contrast['regressions']}, with {contrast['ties']} ties. "
        "The interval includes zero; this does not establish a clear incremental benefit. "
        "This small authored task mix does not establish unseen-task or human-review benefit.</p>"
        "<p>The four-query solver is the label source and resolves all 153 encoded comparisons. "
        "These model judgments do not improve that oracle or establish that English intent was formalized correctly.</p>"
        "<p>Post-run illustrations: inspect the one corrected decision and an equivalent edit the model still rejected.</p>"
        '<div class="policy-example-choices"><button data-policy-open="integer:absolute--drop-conjunct">Inspect the one correction</button>'
        '<button data-policy-open="integer:saturating-increment--tighten-boundary">Inspect a remaining mistake</button></div>'
        "<details><summary>Inspect computational cost</summary>"
        '<div class="policy-table-scroll" role="region" aria-label="Replication computational cost" tabindex="0">'
        '<table class="policy-truth"><caption>153 serial requests per arm; reported tokens and client wall time</caption>'
        '<thead><tr><th scope="col">Evidence arm</th><th scope="col">Input tokens</th>'
        '<th scope="col">Output tokens</th><th scope="col">Wall time</th></tr></thead>'
        f"<tbody>{costs}</tbody></table></div>"
        f"<p>Evidence preparation took {summary['preparation_wall_seconds']:.3f} s to extract and verify previously saved oracle evidence. The original solver run is excluded from this preparation timing. "
        "Token/latency differences are not human effort. Unreported primary failure costs remain unknown.</p></details>"
        '<p><a href="./downloads/witness-review-findings.md">Full findings</a> · '
        '<a href="./downloads/witness-review-summary.json">All attempts and metrics</a> · '
        '<a href="./downloads/witness-review-public-audit.json">Released response fields</a></p>'
    )
    return (
        result,
        "Local replication complete and independently checked; secondary to the incomplete primary attempts.",
    )


def data():
    frozen = json.loads((EXP / "inputs.json").read_text())
    rows, parity = [], []
    hashes = {
        name: sha(ROOT / name)
        for name in (
            "results/study.json",
            "results/applications.json",
            "experiments/witness-review-v2/PROTOCOL.md",
            "experiments/witness-review-v2/inputs.json",
            "experiments/witness-review-v2/input-validation.json",
            "website/review-model.mjs",
        )
    }
    judgments = {}
    audit_path = EXP / "public-audit.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        assert audit["summary_sha256"] == sha(EXP / "analysis-summary.json")
        hashes["experiments/witness-review-v2/public-audit.json"] = sha(audit_path)
        for record in audit["providers"]["local_replication"]["decisions"]:
            judgments.setdefault(record["key"], {})[record["arm"]] = {
                "answer": record["parsed"],
                "publicResponseSha": record["public_response_sha256"],
            }
    for original in frozen["rows"]:
        row = {
            name: original[name]
            for name in (
                "key",
                "cluster",
                "id",
                "task",
                "title",
                "requirement",
                "inputs",
                "outputs",
                "operator",
                "operator_label",
                "reference_pre",
                "reference_post",
                "pre",
                "post",
                "classification",
                "checks",
                "source",
            )
        }
        row["collection"] = row["key"].split(":", 1)[0]
        row["sourceSha"] = hashes[row["source"]]
        row["ast"] = {
            name: tree(row[name]) for name in ("reference_pre", "reference_post", "pre", "post")
        }
        row["examples"] = [stringify(item) for item in original["valid_examples"]]
        row["counterexample"] = (
            stringify(original["selected_evidence"][0])
            if original["classification"] == "changed"
            else None
        )
        row["probe"] = original["selected_probe"]
        row["model_judgments"] = judgments.get(row["key"], {})
        row["evidenceSha"] = hashlib.sha256(
            json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        rows.append(row)
        assignments = list(original["valid_examples"])
        if row["counterexample"]:
            assignments.append({k: int(v) for k, v in row["counterexample"].items()})
        names = row["inputs"] + row["outputs"]
        assignments += [
            dict.fromkeys(names, 9007199254740993),
            dict.fromkeys(names, -9007199254740993),
        ]
        for assignment in assignments:
            checks = {field: bool(evaluate(row[field], assignment)) for field in row["ast"]}
            parity.append(
                {"key": row["key"], "assignment": stringify(assignment), "checks": checks}
            )
    return {
        "schema": 1,
        "rows": rows,
        "provenance": {
            "scope": "Preserved authored integer/application fixtures. Browser arithmetic is restricted to these fixed formulas.",
            "hashes": hashes,
            "primary_status": "Incomplete: unsupported registered model; amended attempt stopped on HTTP 429 after five valid responses. No primary improvement claim.",
            "local_status": model_results()[1],
            "manual_reviews": "Excluded from scientific/model metrics.",
        },
    }, parity


def build_review(content):
    payload, parity = data()
    web = ROOT / "website"
    dist = web / "dist"
    (dist / "policy-review-data.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    (web / "policy-review-parity.json").write_text(json.dumps(parity, separators=(",", ":")) + "\n")
    selected = next(
        r for r in payload["rows"] if r["key"] == "application:inventory--drop-conjunct"
    )
    queue = "".join(
        f'<button data-policy-case="{html.escape(r["key"])}" aria-pressed="{str(r["key"] == selected["key"]).lower()}"><strong>{html.escape(r["title"])}</strong><span>{html.escape(r["operator_label"])}</span></button>'
        for r in payload["rows"]
        if r["collection"] == "application"
    )
    section = (web / "review.html").read_text()
    assignment = selected["counterexample"] or selected["examples"][0]
    fields = "".join(
        f'<label for="policy-value-{index}">{html.escape(name)} <span>{"Input" if name in selected["inputs"] else "Output"}</span><input id="policy-value-{index}" data-policy-value="{html.escape(name)}" type="text" inputmode="text" maxlength="42" required value="{html.escape(assignment[name])}" aria-describedby="policy-input-error" /></label>'
        for index, name in enumerate(selected["inputs"] + selected["outputs"])
    )
    values = {name: int(value) for name, value in assignment.items()}
    ledger = ""
    for label, prefix in (("Reference", "reference_"), ("Proposed", "")):
        legal = bool(evaluate(selected[prefix + "pre"], values))
        post = bool(evaluate(selected[prefix + "post"], values))
        allows = legal and post
        ledger += f'<tr><th scope="row">{label}</th><td>{"Yes" if legal else "No"}</td><td>{("True" if post else "False") if legal else "Not applicable: outside domain"}</td><td class="{"pass" if allows else "fail"}">{"Allowed" if allows else "Rejected"}</td></tr>'
    replacements = {
        "<!-- POLICY_MODEL_RESULTS -->": model_results()[0],
        "<!-- POLICY_FIELDS -->": fields,
        "<!-- POLICY_LEDGER -->": ledger,
        "<!-- POLICY_EXAMPLES -->": '<button data-policy-example="counterexample" aria-pressed="true">Saved counterexample</button><button data-policy-example="example1" aria-pressed="false">Valid reference execution 1</button><button data-policy-example="example2" aria-pressed="false">Valid reference execution 2</button>',
        "<!-- POLICY_QUEUE -->": queue,
        "<!-- POLICY_TITLE -->": html.escape(
            selected["title"] + " / " + selected["operator_label"]
        ),
        "<!-- POLICY_REQUIREMENT -->": html.escape(selected["requirement"]),
        "<!-- POLICY_REFERENCE -->": html.escape(
            "requires " + selected["reference_pre"] + "\nensures " + selected["reference_post"]
        ),
        "<!-- POLICY_CANDIDATE -->": html.escape(
            "requires " + selected["pre"] + "\nensures " + selected["post"]
        ),
    }
    for marker, value in replacements.items():
        section = section.replace(marker, value)
    content = content.replace("<!-- POLICY_REVIEW -->", section)
    study = (web / "witness-study.html").read_text()
    for marker, value in {
        "<!-- POLICY_MODEL_RESULTS -->": model_results()[0],
        "<!-- PRIMARY_STATUS -->": html.escape(payload["provenance"]["primary_status"]),
        "<!-- LOCAL_STATUS -->": html.escape(payload["provenance"]["local_status"]),
    }.items():
        study = study.replace(marker, value)
    content = content.replace("<!-- WITNESS_STUDY -->", study)
    topline = "Judge comparison unrun"
    summary_path = EXP / "analysis-summary.json"
    if summary_path.exists():
        contrast = json.loads(summary_path.read_text())["providers"]["local_replication"][
            "comparisons"
        ]["selected_vs_valid"]
        topline = (
            f"<strong>{contrast['fixes']} extra correction <span>/ 153</span></strong>"
            "<span>One local model; incremental effect uncertain.</span>"
        )
    content = content.replace("<!-- JUDGE_TOPLINE -->", topline)
    embedded = json.dumps(payload, separators=(",", ":")).replace("<", "\\u003c")
    return content.replace(
        "<!-- POLICY_DATA -->",
        '<script type="application/json" id="policy-data">' + embedded + "</script>",
    )
