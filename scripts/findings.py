#!/usr/bin/env python3
"""Validate redacted reviews and maintain a private, append-only review series."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import quote

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"
LEVELS = {"low": "note", "medium": "warning", "high": "error", "critical": "error"}
MAX_BYTES = 8 * 1024 * 1024


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def fingerprint(*parts):
    return sha256(encode(parts)).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def load(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("Expected a regular JSON file up to 8 MiB")
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def validate(value, schema, field="review"):
    """Enforce the small vocabulary used in both bundled schemas."""
    kind = schema["type"]
    if isinstance(kind, list) and value is None and "null" in kind:
        return
    if kind == "object":
        if type(value) is not dict or set(schema["required"]) - value.keys() or value.keys() - schema["properties"].keys():
            raise ValueError(f"Missing or unexpected fields in {field}")
        for key, item in value.items():
            validate(item, schema["properties"][key], key)
    elif kind == "array":
        if type(value) is not list or len(value) > schema["maxItems"]:
            raise ValueError(f"Invalid collection in {field}")
        for item in value:
            validate(item, schema["items"], field)
    elif kind == "integer":
        if (type(value) is not int or value != schema.get("const", value)
                or not schema.get("minimum", value) <= value <= schema.get("maximum", value)):
            raise ValueError(f"Invalid integer in {field}")
    elif kind in ("string", ["string", "null"]):
        if (type(value) is not str or not value.strip() or value != value.strip()
                or not value.isprintable() or len(value) > schema.get("maxLength", 2048)
                or value not in schema.get("enum", [value])
                or not re.search(schema.get("pattern", "."), value)):
            raise ValueError(f"Invalid text in {field}")
    else:
        raise ValueError("Unsupported schema type")


def check(review):
    version = 2 if isinstance(review, dict) and review.get("schemaVersion") == 2 else 1
    validate(review, load(SCHEMAS / f"review-v{version}.schema.json"))
    if version == 2 and date.fromisoformat(review["reviewedOn"]) > date.today():
        raise ValueError("Review date is in the future")
    if len(encode(review)) > MAX_BYTES:
        raise ValueError("Canonical review exceeds 8 MiB")
    if review["coverage"] != "complete" and review["resolutions"]:
        raise ValueError("Resolution requires complete coverage")
    if review["coverage"] == "blocked" and review["findings"]:
        raise ValueError("A blocked review cannot establish findings")
    seen = set()
    for item in review["findings"] + review["resolutions"]:
        if item["id"] in seen:
            raise ValueError("Duplicate or contradictory finding ID")
        seen.add(item["id"])
    for finding in review["findings"]:
        if any(part in ("", ".", "..") for part in finding["path"].split("/")):
            raise ValueError("Use a repository-relative source location")


def sarif(review):
    """Convert a checked, complete review. Keep rule and issue identity separate."""
    results, rules = [], {}
    for item in review["findings"]:
        rule = item["ruleId"]
        rules[rule] = {"id": rule, "shortDescription": {"text": rule.replace("-", " ")}}
        properties = {k: item[k] for k in ("id", "severity", "confidence", "evidenceKind",
                                           "evidence", "remediation", "verification", "cwe") if k in item}
        results.append({
            "ruleId": rule, "level": LEVELS[item["severity"]],
            "message": {"text": item["title"] + ". " + item["impact"]},
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": quote(item["path"], safe="/")},
                "region": {"startLine": item["line"]},
            }}],
            "partialFingerprints": {"securityAuditId/v1": fingerprint(
                review["repository"], review["scope"], rule, item["id"])},
            "properties": properties,
        })
    return {"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "runs": [{"tool": {"driver": {"name": "Security Audit", "version": ("0.7.0" if "reviewedOn" in review else "0.6.0"),
                                          "rules": list(rules.values())}},
                      "automationDetails": {"id": "security-audit/" + review["scope"] + "/"},
                      "properties": {"revision": review["revision"], "repository": review["repository"],
                                     "limits": review["limits"]}, "results": results}]}


def metrics(state, reviewed_on):
    """Current open episodes, including the last known severity of unseen items."""
    severity = dict.fromkeys(LEVELS, 0)
    ages = dict.fromkeys(("under30", "days30to89", "days90plus", "unknown"), 0)
    today = date.fromisoformat(reviewed_on)
    for item in state.values():
        if item["status"] == "resolved":
            continue
        severity[item["severity"]] += 1
        opened = item["opened"]
        if opened is None:
            ages["unknown"] += 1
        else:
            days = (today - date.fromisoformat(opened)).days
            ages["under30" if days < 30 else "days30to89" if days < 90 else "days90plus"] += 1
    return {"reviewedOn": reviewed_on, "severity": severity, "ageDays": ages}


def transition(review, prior, state, sequence):
    check(review)
    reviewed_on = review.get("reviewedOn")
    if prior and "reviewedOn" in prior and (not reviewed_on or reviewed_on < prior["reviewedOn"]):
        raise ValueError("A dated series requires nondecreasing review dates")
    scope = fingerprint(review["repository"], review["scope"])
    if review["previous"] != (prior["reviewHash"] if prior else None):
        raise ValueError("Stale or missing previous review digest")
    if prior and (prior["repository"] != review["repository"] or scope != prior["scopeHash"]):
        raise ValueError("Repository or scope changed. Start a separate history")
    updated = {key: dict(item, status="unverified" if item["status"] != "resolved" else "resolved")
               for key, item in state.items()}
    changes = {key: [] for key in ("new", "persistent", "reopened", "unverified", "resolved", "escalated")}
    for item in review["findings"]:
        key = item["id"]
        old = state.get(key)
        if old and item["ruleId"] != old["ruleId"]:
            raise ValueError("An existing ID changed rule")
        status = "new" if not old else "reopened" if old["status"] == "resolved" else "persistent"
        if status == "persistent" and list(LEVELS).index(item["severity"]) > list(LEVELS).index(old["severity"]):
            changes["escalated"].append(key)
        opened = old["opened"] if status == "persistent" else reviewed_on
        updated[key] = {"opened": opened, "ruleId": item["ruleId"], "severity": item["severity"], "status": status}
        changes[status].append(key)
    for resolution in review["resolutions"]:
        key = resolution["id"]
        if key not in state or state[key]["status"] == "resolved":
            raise ValueError("Resolution must reference an open finding")
        updated[key]["status"] = "resolved"
        changes["resolved"].append(key)
    changes["unverified"] = sorted(key for key, item in updated.items() if item["status"] == "unverified")
    receipt = {"schemaVersion": 1, "repository": review["repository"], "scopeHash": scope,
               "sequence": sequence, "reviewHash": sha256(encode(review)).hexdigest(),
               "revision": review["revision"], "previous": review["previous"],
               "coverage": review["coverage"], "counts": {k: len(v) for k, v in changes.items()}}
    if reviewed_on:
        receipt.update(schemaVersion=2, **metrics(updated, reviewed_on))
    version = receipt["schemaVersion"]
    validate(receipt, load(SCHEMAS / f"summary-v{version}.schema.json"))
    files = {"review.json": review, "summary.json": receipt, "changes.json": changes}
    if review["coverage"] == "complete":
        files["review.sarif"] = sarif(review)
    return files, updated


def verified_records(history):
    """Yield each summary and state after checking every file in its record."""
    if history.is_symlink():
        raise ValueError("Use a dedicated history directory, not a symlink")
    prior, state = None, {}
    if history.exists():
        for sequence, folder in enumerate(sorted(history.iterdir()), 1):
            if folder.name != f"{sequence:08d}" or folder.is_symlink() or not folder.is_dir():
                raise ValueError("Unexpected entry or gap in history")
            files, state = transition(load(folder / "review.json"), prior, state, sequence)
            if set(files) != {p.name for p in folder.iterdir()}:
                raise ValueError("Unexpected history inventory")
            for name, data in files.items():
                path = folder / name
                expected = encode(data)
                if (path.is_symlink() or not path.is_file() or path.stat().st_size != len(expected)
                        or path.read_bytes() != expected):
                    raise ValueError("Changed history record")
            prior = files["summary.json"]
            yield prior, state


def replay(history):
    prior, state = None, {}
    for summary, current in verified_records(history):
        prior, state = summary, current
    return prior, state


def record(review, history, apply=False):
    prior, state = replay(history)
    files, _ = transition(review, prior, state, 1 if not prior else prior["sequence"] + 1)
    if apply:
        history.mkdir(mode=0o700, parents=True, exist_ok=True)
        destination = history / f"{files['summary.json']['sequence']:08d}"
        with tempfile.TemporaryDirectory(dir=history, prefix=".pending-") as staging:
            for name, value in files.items():
                with (Path(staging) / name).open("xb") as output:
                    output.write(encode(value))
            if destination.exists() or destination.is_symlink():
                raise ValueError("Concurrent update. Recheck the baseline")
            Path(staging).rename(destination)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, nargs="?", help="omit to verify and show the current baseline")
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--apply", action="store_true", help="append a verified record")
    parser.add_argument("--fail-on-regression", action="store_true")
    args = parser.parse_args()
    try:
        if not args.review:
            if args.apply or args.fail_on_regression:
                parser.error("Provide a review for recording or regression checks")
            summary, _ = replay(args.history)
            print(json.dumps(summary, indent=2))
            return 0
        files = record(load(args.review), args.history, args.apply)
        print(json.dumps({"recorded": args.apply, "summary": files["summary.json"]}, indent=2))
        if args.fail_on_regression:
            if files["summary.json"]["coverage"] != "complete" or files["changes.json"]["unverified"]:
                return 2
            if any(files["changes.json"][k] for k in ("new", "reopened", "escalated")):
                return 3
        return 0
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
