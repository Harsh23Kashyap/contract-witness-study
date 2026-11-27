"""Render application evidence and the guarantee figure from saved studies."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def augment(content):
    app = json.loads((ROOT / "results/applications.json").read_text())
    original = json.loads((ROOT / "results/study.json").read_text())
    labels = {r["task"]: r["title"] for r in app["rows"]}
    buttons = "".join(
        f'<button data-application="{key}" aria-pressed="{str(key == "inventory").lower()}">{html.escape(label)}</button>'
        for key, label in labels.items()
    )
    bars = []
    table = [
        '<table><caption>Application-contract outcomes</caption><thead><tr><th scope="col">Policy</th><th scope="col">Equivalent</th><th scope="col">Changed</th></tr></thead><tbody>'
    ]
    for i, (key, label) in enumerate(labels.items()):
        counts = app["summary"]["by_application"][key]
        eq = counts.get("equivalent", 0)
        changed = counts.get("changed", 0)
        y = 24 + i * 52
        bars.append(
            f'<text x="0" y="{y + 18}" fill="currentColor">{html.escape(label)}</text><rect x="220" y="{y}" width="{eq * 25}" height="28" rx="4" class="bar-equivalent"/><rect x="{220 + eq * 25}" y="{y}" width="{changed * 25}" height="28" rx="4" class="bar-changed"/><text x="{232 + (eq + changed) * 25}" y="{y + 18}" fill="currentColor">{eq + changed}</text>'
        )
        table.append(
            f'<tr><th scope="row">{html.escape(label)}</th><td>{eq}</td><td>{changed}</td></tr>'
        )
    chart = (
        '<div class="chart-key"><span><i class="key-dot"></i>Equivalent</span><span><i class="key-dot negative"></i>Changed</span></div><svg class="diagram-svg" viewBox="0 0 520 348" role="img" aria-label="Application policy mutation outcomes; exact counts in the following table">'
        + "".join(bars)
        + "</svg>"
    )
    section = (
        (ROOT / "website/application.html")
        .read_text()
        .replace("<!-- APPLICATION_BUTTONS -->", buttons)
        .replace("<!-- APPLICATION_CHART -->", chart)
        .replace("<!-- APPLICATION_TABLE -->", "".join(table) + "</tbody></table>")
    )
    s = app["summary"]
    section = section.replace(
        "<!-- APPLICATION_SUMMARY -->",
        f"{s['evaluated']} application contracts checked: {s['classifications']['changed']} changed, {s['classifications']['equivalent']} equivalent. {s['skipped']} edits were inapplicable; no query was unresolved.",
    )
    content = content.replace("<!-- APPLICATION_LAB -->", section)
    payload = {
        "summary": app["summary"],
        "rows": app["rows"],
        "hero_cases": [
            r
            for r in original["rows"]
            if r["id"]
            in ["absolute--drop-conjunct", "absolute--double-negation", "maximum--restrict-input"]
        ],
    }
    content = content.replace(
        "<!-- APPLICATION_DATA -->",
        '<script id="application-data" type="application/json">'
        + json.dumps(payload, separators=(",", ":")).replace("<", chr(92) + "u003c")
        + "</script>",
    )
    return content
