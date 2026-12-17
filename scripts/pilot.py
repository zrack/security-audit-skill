#!/usr/bin/env python3
"""Prepare and blind a four-session fixture rehearsal. Never start a provider or infer grades."""

import argparse
from itertools import product
import json
from pathlib import Path
import re
from secrets import SystemRandom, token_hex
import tempfile

from evaluate import EvaluationError, check, digest, matrix, prepare
from findings import encode, load

ROOT = Path(__file__).resolve().parents[1]
CASE = "fixture-assertion"
SLOTS = tuple(f"{host}-{variant}" for host, variant in product(("claude", "codex"), ("off", "candidate")))
DIMENSIONS = ("provenance", "mapping", "testDefect", "repair")


def save(path, obj):
    with path.open("xb") as out:
        out.write(encode(obj))


def delivery(run, inline):
    """Keep the question and supplied inputs matched across host-specific prefixes."""
    text = (run / "prompt.txt").read_text(encoding="utf-8")
    if inline:
        text += ("\nThe files are attached verbatim below. Use these contents directly. "
                 "Return only your report in at most 380 words.\n")
        for name in sorted(load(run / "manifest.json")["input_sha256"]):
            data = (run / "workspace" / name).read_text(encoding="utf-8")
            text += f"\n--- {name} ---\n{data}"
    return text.encode()


def start(directory, source, inline=False):
    if directory.resolve().is_relative_to(source.resolve()) or directory.resolve().is_relative_to(ROOT):
        raise EvaluationError("Keep pilot data outside source checkouts")
    directory.mkdir(mode=0o700, parents=True)
    order = list(SLOTS)
    SystemRandom().shuffle(order)
    manifests, requests = {}, {}
    for slot in order:
        host, variant = slot.split("-")
        run = directory / slot
        prepare(source, CASE, host, run, variant=variant)
        manifests[slot] = digest((run / "manifest.json").read_bytes())
        data = delivery(run, inline)
        (run / "request.txt").write_bytes(data)
        requests[slot] = digest(data)
    plan = {"order": order, "manifests": manifests, "requests": requests, "inline": inline,
            "rubric": digest((source / "evals/rubric.md").read_bytes())}
    save(directory / "plan.json", plan)
    return {"order": order, "planned": len(order)}


def verify(directory):
    plan = load(directory / "plan.json")
    if (sorted(plan["order"]) != sorted(SLOTS)
            or plan["rubric"] != digest((ROOT / "evals/rubric.md").read_bytes())):
        raise EvaluationError("Unexpected pilot plan or rubric")
    inputs = set()
    candidates = set()
    for slot in SLOTS:
        run = directory / slot
        path = run / "manifest.json"
        if run.is_symlink() or digest(path.read_bytes()) != plan["manifests"][slot]:
            raise EvaluationError("Changed pilot manifest")
        request = run / "request.txt"
        if request.is_symlink() or digest(request.read_bytes()) != plan["requests"][slot]:
            raise EvaluationError("Changed pilot request")
        item = load(path)
        if (item["run_id"] != slot or item["case_id"] != CASE
                or [item["host"], item["variant"]] != slot.split("-")):
            raise EvaluationError("Unexpected host, condition or task")
        inputs.add(digest(encode([item[key] for key in ("task_sha256", "input_sha256", "suite_sha256")])))
        if item["variant"] == "candidate":
            candidates.add(digest(encode(item["skill_sha256"])))
        if bool(item["skill_sha256"]) != (item["variant"] == "candidate"):
            raise EvaluationError("Wrong skill inventory")
    if len(inputs) != 1 or len(candidates) != 1:
        raise EvaluationError("Conditions differ in more than the intended treatment")


def observations(directory):
    verify(directory)
    runs = [directory / slot for slot in SLOTS if (directory / slot / "result.json").exists()]
    if not runs:
        return {}
    with tempfile.TemporaryDirectory() as tmp:
        rows = matrix(runs, Path(tmp) / "verified")
    return {row["run_id"]: row for row in rows}


def eligible(directory, slot, row):
    return (row["fixture_status"] == "valid" and row["integrity"] == "pass"
            and row["invocation"] == "verified" and check(directory / slot)["matching"])


def status(directory):
    """Expose missing sessions and invalid evidence without releasing any report content."""
    rows = observations(directory)
    states = {}
    for slot in SLOTS:
        row = rows.get(slot)
        if not check(directory / slot)["matching"]:
            states[slot] = "workspace-changed"
        elif row is None:
            states[slot] = "awaiting-record"
        elif not row["report"]:
            states[slot] = "missing-report"
        elif not eligible(directory, slot, row):
            states[slot] = "unverified-or-invalid"
        else:
            states[slot] = "ready"
    return {"planned": len(states), "ready": sum(state == "ready" for state in states.values()),
            "slots": states}


def blind(directory):
    rows = observations(directory)
    missing = {}
    mapping = {}
    template = {}
    reports = {}
    order = list(SLOTS)
    SystemRandom().shuffle(order)
    for slot in order:
        row = rows.get(slot)
        if row is None or not row["report"]:
            missing[slot] = "missing-report"
            continue
        if not eligible(directory, slot, row):
            missing[slot] = "unverified-or-invalid"
            continue
        key = token_hex(8)
        report = (directory / slot / "report.md").read_bytes()
        if digest(report) != row["report"]["sha256"]:
            raise EvaluationError("Changed report")
        mapping[key] = slot
        reports[key] = report
        template[key] = {"sha256": digest(report), **dict.fromkeys(DIMENSIONS), "unsupported": None, "notes": ""}
    if reports:
        dest = directory / "blind"
        dest.mkdir(mode=0o700)
        for key, data in reports.items():
            (dest / f"{key}.md").write_bytes(data)
        save(dest / "grades.json", {"grader": "", "reports": template})
        save(directory / "private-key.json", mapping)
    return {"planned": 4, "ready": len(reports), "excluded": missing}


def tally(directory, first, second):
    rows = observations(directory)
    mapping = load(directory / "private-key.json")
    if (not mapping or len(set(mapping.values())) != len(mapping)
            or not set(mapping.values()) <= set(SLOTS)
            or any(not re.fullmatch(r"[0-9a-f]{16}", key) for key in mapping)):
        raise EvaluationError("Invalid slot mapping")
    if set(mapping.values()) != {slot for slot, row in rows.items()
                                 if row["report"] and eligible(directory, slot, row)}:
        raise EvaluationError("Invalid slot mapping")
    scores = {}
    graders = set()
    for path in (first, second):
        sheet = load(path)
        grader = sheet["grader"].strip().casefold()
        if not grader or grader in graders or set(sheet["reports"]) != set(mapping):
            raise EvaluationError("Require two distinct graders covering the same masked reports")
        graders.add(grader)
        for key, slot in mapping.items():
            grade = sheet["reports"][key]
            row = rows[slot]
            if (grade["sha256"] != row["report"]["sha256"]
                    or digest((directory / "blind" / f"{key}.md").read_bytes()) != grade["sha256"]):
                raise EvaluationError("Report or eligibility changed during grading")
            values = [grade[dimension] for dimension in DIMENSIONS]
            if (any(type(n) is not int or n not in (0, 1, 2) for n in values)
                    or type(grade["unsupported"]) is not bool or not grade["notes"].strip()):
                raise EvaluationError("Require four 0–2 grades, an unsupported-claim flag and evidence notes")
            scores.setdefault(slot, []).append({"scores": values, "total": sum(values),
                                                "unsupported": grade["unsupported"]})
    pairs = {}
    for host in ("claude", "codex"):
        a, b = (host + suffix for suffix in ("-off", "-candidate"))
        if a not in scores or b not in scores:
            pairs[host] = "incomplete"
        elif any(rows[a][field] != rows[b][field] or rows[a][field].strip().casefold() == "unknown"
                 for field in ("model", "host_version")):
            pairs[host] = "unmatched-settings"
        else:
            pairs[host] = [y["total"] - x["total"] for x, y in zip(scores[a], scores[b])]
    return {"planned": 4, "graded": len(scores), "grades": scores, "pairedDeltas": pairs,
            "disagreements": sorted(slot for slot, (a, b) in scores.items() if a != b)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "status", "blind", "score"):
        sub = commands.add_parser(name)
        sub.add_argument("directory", type=Path)
        if name == "prepare":
            sub.add_argument("--source", type=Path, default=ROOT)
            sub.add_argument("--inline", action="store_true", help="Attach the six fixture files to each request")
        elif name == "score":
            sub.add_argument("sheets", type=Path, nargs=2)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = start(args.directory, args.source, args.inline)
        elif args.command == "status":
            result = status(args.directory)
        elif args.command == "blind":
            result = blind(args.directory)
        else:
            result = tally(args.directory, *args.sheets)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
