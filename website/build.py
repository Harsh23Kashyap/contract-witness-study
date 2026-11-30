"""Build the static explorer and its inspectable source package."""

import hashlib
import base64
import html
import json
import shutil
import zipfile
import re
from pathlib import Path

from lab_build import augment
from review_build import build_review

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "website"
DIST = WEB / "dist"


def build():
    data = json.loads((ROOT / "results/study.json").read_text())
    assert data["summary"]["evaluated"] == 101 and data["summary"]["domain_only_changes"] == 12
    assert data["summary"]["classifications"] == {"equivalent": 43, "changed": 58}
    DIST.mkdir(exist_ok=True)
    downloads = DIST / "downloads"
    downloads.mkdir(exist_ok=True)
    rows = data["rows"]
    esc = html.escape
    tasks = {r["task"]: r["title"] for r in rows}
    operators = {r["operator"]: r["operator_label"] for r in rows}
    options = lambda items: "".join(
        f'<option value="{esc(k)}">{esc(v)}</option>' for k, v in items.items()
    )
    chart = [
        '<svg viewBox="0 0 640 472" role="img" aria-labelledby="operator-title"><title id="operator-title">Equivalent and changed contracts by operator. Exact values follow in the data table.</title>'
    ]
    table = [
        '<table><caption>Applicable contracts by operator</caption><thead><tr><th scope="col">Operator</th><th scope="col">Equivalent</th><th scope="col">Changed</th><th scope="col">Skipped</th></tr></thead><tbody>'
    ]
    for i, (key, label) in enumerate(operators.items()):
        counts = data["summary"]["by_operator"][key]
        equivalent, changed = counts.get("equivalent", 0), counts.get("changed", 0)
        skipped = sum(r["operator"] == key for r in data["skipped"])
        y = 16 + i * 48
        chart += [
            f'<text x="0" y="{y + 21}" fill="currentColor">{esc(label)}</text>',
            f'<rect x="210" y="{y}" width="{equivalent * 28}" height="32" rx="3" class="bar-equivalent"/>',
            f'<rect x="{210 + equivalent * 28}" y="{y}" width="{changed * 28}" height="32" rx="3" class="bar-changed"/>',
            f'<text x="{226 + (equivalent + changed) * 28}" y="{y + 21}" fill="currentColor">{equivalent + changed}</text>',
        ]
        table.append(
            f'<tr><th scope="row">{esc(label)}</th><td>{equivalent}</td><td>{changed}</td><td>{skipped}</td></tr>'
        )
    chart.append("</svg>")
    table.append("</tbody></table>")
    initial = "".join(
        f'<button data-case="{r["id"]}" aria-pressed="{str(r["id"] == "absolute--drop-conjunct").lower()}"><strong>{esc(r["title"])}</strong><span>{esc(r["operator_label"])} / {esc(r["classification"])}</span></button>'
        for r in rows
    )
    detail = "<h3>Absolute value / Drop a conjunct</h3><p>Input x = −1, output r = −1. The candidate permits this output; the reference requires non-negativity.</p><pre>Reference: r &gt;= 0 and (r == x or r == -x)\nCandidate: r == x or r == -x</pre>"
    content = (WEB / "template.html").read_text()
    replacements = {
        "/* STYLES */": (WEB / "style.css").read_text()
        + (WEB / "lab.css").read_text()
        + (WEB / "review.css").read_text()
        + (WEB / "reading.css").read_text(),
        "<!-- EDITOR -->": (WEB / "editor.html").read_text(),
        "<!-- TASK_OPTIONS -->": options(tasks),
        "<!-- OPERATOR_OPTIONS -->": options(operators),
        "<!-- OPERATOR_CHART -->": "".join(chart),
        "<!-- OPERATOR_TABLE -->": "".join(table),
        "<!-- INITIAL_LIST -->": initial,
        "<!-- INITIAL_DETAIL -->": detail,
        "/* DATA */": json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"),
        "APP_VERSION": hashlib.sha256((WEB / "app.js").read_bytes()).hexdigest()[:12],
    }
    for key, value in replacements.items():
        content = content.replace(key, value)
    content = augment(content).replace(
        "LAB_VERSION", hashlib.sha256((WEB / "lab.js").read_bytes()).hexdigest()[:12]
    )
    content = build_review(content)
    versions = {}
    for name in (
        "reading.js",
        "motion.js",
        "application-model.mjs",
        "review-model.mjs",
        "app.js",
        "lab.js",
        "review.js",
    ):
        code = (WEB / name).read_text()
        for dependency, version in versions.items():
            code = code.replace(f'"./{dependency}"', f'"./{dependency}?v={version}"')
        (DIST / name).write_text(code)
        versions[name] = hashlib.sha256(code.encode()).hexdigest()[:12]

    def bind_script(match):
        name = match[2][2:]
        integrity = base64.b64encode(hashlib.sha256((DIST / name).read_bytes()).digest()).decode()
        return f'{match[1]}./{name}?v={versions[name]}" integrity="sha256-{integrity}" crossorigin="anonymous"'

    content = re.sub(
        r'(<script\b[^>]*\bsrc=")(\./(?:app|lab|review)\.js)(?:\?[^"]*)?"', bind_script, content
    )
    (DIST / "index.html").write_text(content)
    shutil.copytree(WEB / "fonts", DIST / "fonts", dirs_exist_ok=True)
    (DIST / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#46677c"/><path d="m8 16 5 5 11-12" fill="none" stroke="#fbfcfd" stroke-width="3"/></svg>'
    )
    (DIST / ".nojekyll").touch()
    reports = {
        "FINDINGS.md": "findings.md",
        "PROTOCOL.md": "protocol.md",
        "SOURCES.md": "sources.md",
        "NOTES.md": "notes.md",
        "results/study.json": "study.json",
        "results/validation.json": "validation.json",
        "results/applications.json": "applications.json",
        "APPLICATION_PROTOCOL.md": "application-protocol.md",
        "APPLICATION_FINDINGS.md": "application-findings.md",
        "experiments/witness-review-v2/PROTOCOL.md": "witness-review-protocol.md",
        "experiments/witness-review-v2/AMENDMENTS.md": "witness-review-amendments.md",
    }
    for source, target in reports.items():
        shutil.copy2(ROOT / source, downloads / target)
    for source, target in (
        ("FINDINGS.md", "findings.md"),
        ("analysis-summary.json", "summary.json"),
        ("public-audit.json", "public-audit.json"),
    ):
        path = ROOT / "experiments/witness-review-v2" / source
        if path.exists():
            shutil.copy2(path, downloads / ("witness-review-" + target))
    members = [
        ROOT / p
        for p in [
            "README.md",
            "PROTOCOL.md",
            "FINDINGS.md",
            "SOURCES.md",
            "NOTES.md",
            "CLAIMS.md",
            "pyproject.toml",
            "uv.lock",
            "LICENSE",
        ]
    ]
    members += list((ROOT / "scripts").glob("*.py")) + list((ROOT / "tests").glob("*.py"))
    members += [ROOT / "results/study.json", ROOT / "results/validation.json"]
    members += [
        ROOT / "FOLLOWUP.md",
        ROOT / "APPLICATION_PROTOCOL.md",
        ROOT / "APPLICATION_FINDINGS.md",
        ROOT / "results/applications.json",
    ]
    members += [p for p in WEB.iterdir() if p.is_file()]
    members += list((WEB / "fonts").glob("*"))
    members += [
        p
        for p in (ROOT / "experiments/witness-review-v2").rglob("*")
        if p.is_file()
        and "runs" not in p.parts
        and "__pycache__" not in p.parts
        and p.name != "primary-context.json"
    ]
    with zipfile.ZipFile(downloads / "source.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(members):
            info = zipfile.ZipInfo(str(p.relative_to(ROOT)), (2026, 11, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, p.read_bytes())
    print(
        f"Built {DIST}: {len(rows)} contracts, embedded saved results, {len(members)} source-bundle files"
    )


if __name__ == "__main__":
    build()
