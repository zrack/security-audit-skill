#!/usr/bin/env python3
"""Render local Security Audit histories into one offline HTML report."""

import argparse
from base64 import b64encode
from hashlib import sha256
from collections import Counter
from datetime import date
from html import escape
import os
from pathlib import Path
import re
from string import Template

from findings import verified_records

SEVERITY = {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low", "unknown": "Unknown"}
AGE = {"under30": "Under 30 days", "days30to89": "30–89 days", "days90plus": "90+ days", "unknown": "Unknown"}
OPEN = ("new", "persistent", "reopened", "unverified")


def outstanding(row):
    return sum(row["counts"][key] for key in OPEN)


def collect(histories, expected):
    """Reject missing inputs and overlapping copies before computing totals."""
    series = {}
    for path in histories:
        rows = [row for row, _ in verified_records(path)]
        if not rows:
            raise ValueError("Each history must contain at least one recorded review")
        key = rows[0]["repository"], rows[0]["scopeHash"]
        if key in series:
            raise ValueError("Duplicate repository and scope. Choose one authoritative history")
        series[key] = rows
    if not series:
        raise ValueError("Provide at least one history")
    for slug in expected:
        if len(slug) > 160 or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*/[a-z0-9][a-z0-9._-]*", slug):
            raise ValueError("Expected a lowercase namespace/project identifier")
    missing = set(expected) - {name for name, _ in series}
    return series, missing


def chart(rows, field, labels):
    totals = Counter()
    for row in rows:
        totals.update(row.get(field, {"unknown": outstanding(row)}))
    total = sum(totals.values())
    return "".join(
        f'<div class="band {key}"><span>{label}</span>'
        f'<progress aria-label="{label}" max="{total or 1}" value="{totals[key]}"></progress>'
        f'<b>{totals[key]}</b></div>' for key, label in labels.items()
    )


def flags(row):
    c = row["counts"]
    sev = row.get("severity", {})
    return {
        "urgent": sev.get("critical", 0) + sev.get("high", 0),
        "regression": c["new"] + c["escalated"] + c["reopened"],
        "gap": row["coverage"] != "complete" or c["unverified"],
        "aged": row.get("ageDays", {}).get("days90plus", 0),
        "repeat": c["persistent"] + c["reopened"],
        "unknown": "severity" not in row or row["ageDays"]["unknown"],
    }


def priority(row):
    f = flags(row)
    return (-f["urgent"], -f["regression"], -bool(f["gap"]), -f["aged"],
            -outstanding(row), row["repository"], row["scopeHash"])


def timeline(rows):
    columns = ["Review", "Coverage", "Open", "Critical", "High", "Medium", "Low", "90+ days",
               "New", "Persistent", "Escalated", "Reopened", "Unverified", "Resolved"]
    headers = "".join(f'<th scope="col">{label}</th>' for label in columns)
    body = []
    for row in reversed(rows):
        stamp = row.get("reviewedOn", "Undated")
        values = [row["coverage"], outstanding(row)]
        values.extend(row.get("severity", {}).get(k, "—") for k in ("critical", "high", "medium", "low"))
        values.append(row.get("ageDays", {}).get("days90plus", "—"))
        values.extend(row["counts"][k] for k in ("new", "persistent", "escalated", "reopened", "unverified", "resolved"))
        cells = "".join(f"<td>{escape(str(v))}</td>" for v in values)
        body.append(f'<tr><th scope="row">#{row["sequence"]} · {stamp}</th>{cells}</tr>')
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="Review history">'
            f'<table><caption>Review history · latest first · — means unavailable</caption>'
            f'<thead><tr>{headers}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def scope_card(rows):
    row = rows[-1]
    name, scope = escape(row["repository"]), row["scopeHash"]
    c, f = row["counts"], flags(row)
    tags = " ".join(key for key, value in f.items() if value)
    cues = []
    if f["urgent"]:
        cues.append(f'{f["urgent"]} high or critical')
    if f["aged"]:
        cues.append(f'{f["aged"]} aged 90+ days')
    if c["unverified"]:
        cues.append(f'{c["unverified"]} unverified')
    if f["unknown"]:
        cues.append("Incomplete age or severity data")
    if not cues:
        cues.append("Review coverage" if f["gap"] else "Open findings" if outstanding(row) else "No open findings")
    status = "danger" if f["urgent"] else "watch" if outstanding(row) or f["gap"] else "clear"
    return f"""<details data-tags="{tags}" data-name="{name} {scope}">
<summary><span><b>{name}</b><small>{scope[:12]} · {row.get("reviewedOn", "Undated")}</small></span>
<span class="{status}"><b>{outstanding(row)} open</b><small>{row["coverage"].capitalize()} coverage</small></span>
<span>{' · '.join(cues)}<small>{c['new']} new · {c['persistent']} persistent · {c['reopened']} reopened · {c['escalated']} escalated</small></span></summary>
{timeline(rows)}<p>Scope digest <code>{scope}</code></p></details>"""


def render(series, missing):
    latest = sorted((rows[-1] for rows in series.values()), key=priority)
    names = {row["repository"] for row in latest}
    gaps = {row["repository"] for row in latest if flags(row)["gap"]} | missing
    cards = "".join(scope_card(series[row["repository"], row["scopeHash"]]) for row in latest)
    absent = "".join(
        f'<div class="absent" data-tags="gap" data-name="{escape(name)}">'
        f'<b>{escape(name)}</b> · No history supplied</div>' for name in sorted(missing))
    template = Template(Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8"))
    script = template.template.split("<script>", 1)[1].split("</script>", 1)[0]
    return template.substitute(
        script_hash=b64encode(sha256(script.encode()).digest()).decode(),
        generated=date.today().isoformat(), reviewed=len(names), total=len(names | missing),
        scopes=len(series), gaps=len(gaps), outstanding=sum(map(outstanding, latest)),
        urgent=sum(flags(row)["urgent"] for row in latest),
        severity=chart(latest, "severity", SEVERITY), ages=chart(latest, "ageDays", AGE),
        cards=absent + cards,
    )


def build(histories, output, expected=()):
    if output.is_symlink() or output.suffix.lower() != ".html":
        raise ValueError("Choose a new HTML file")
    target = output.resolve()
    if (any(target.is_relative_to(directory.resolve()) for directory in histories)
            or any((directory / ".git").exists() for directory in target.parents)):
        raise ValueError("Keep the report outside histories and Git worktrees")
    page = render(*collect(histories, expected))
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="append", type=Path, required=True, help="repeat for each review series")
    parser.add_argument("--expect", action="append", default=[], help="expected namespace/project, repeatable")
    parser.add_argument("--output", type=Path, required=True, help="new private HTML file")
    args = parser.parse_args()
    try:
        build(args.history, args.output, args.expect)
    except (OSError, ValueError, RecursionError, RuntimeError) as error:
        parser.error(str(error))
    print("Created private dashboard")


if __name__ == "__main__":
    main()
