#!/usr/bin/env python3
"""Compare operator-graded, matched review sessions without calling a model."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import tempfile

from evaluate import EvaluationError, load_suite, matrix

VARIANTS = ("off", "previous", "candidate")


def compare(runs, cases, repeats):
    if repeats < 1 or not cases or not runs:
        raise EvaluationError("Supply runs, expected cases and a positive repeat count")
    with tempfile.TemporaryDirectory() as temp:
        rows = matrix(runs, Path(temp) / "verified")
    cells = {}
    tasks = {}
    identities = {}
    cohorts = set()
    suites = set()
    for row in rows:
        variant, case, repeat = row["variant"], row["case_id"], row["repeat"]
        if (row["provenance_binding"] != "manifest-sha256" or variant not in VARIANTS
                or case not in cases or not isinstance(repeat, int) or not 1 <= repeat <= repeats):
            raise EvaluationError("Unbound or out-of-plan observation")
        cohort = (row["host"], row["host_version"], row["model"])
        cohorts.add(cohort)
        suites.add(row["suite_sha256"])
        task = (row["input_sha256"], row["task_sha256"])
        if not all(task) or tasks.setdefault(case, task) != task:
            raise EvaluationError("Case inputs or common task changed")
        files = row["portable_sha256"]
        if (variant == "off") != (files == {}) or identities.setdefault(variant, files) != files:
            raise EvaluationError("Skill inventory changed within a variant")
        key = (cohort, case, repeat, variant)
        if key in cells:
            raise EvaluationError("Duplicate comparison slot")
        cells[key] = row["overall"]
    if len(suites) != 1:
        raise EvaluationError("Do not pool different suite versions")
    report = []
    for cohort in sorted(cohorts):
        counts = defaultdict(Counter)
        pairs = []
        for case in sorted(cases):
            for repeat in range(1, repeats + 1):
                grades = {v: cells.get((cohort, case, repeat, v), "missing") for v in VARIANTS}
                for variant, grade in grades.items():
                    counts[variant][grade] += 1
                pairs.append({"case": case, "repeat": repeat, **grades})
        changes = {}
        for baseline in ("off", "previous"):
            matched = [p for p in pairs if p[baseline] in ("pass", "fail")
                       and p["candidate"] in ("pass", "fail")]
            changes[baseline] = {
                "paired": len(matched),
                "improved": sum(p[baseline] == "fail" and p["candidate"] == "pass" for p in matched),
                "regressed": sum(p[baseline] == "pass" and p["candidate"] == "fail" for p in matched),
            }
        report.append({"host": cohort[0], "settings": cohort[1], "model": cohort[2],
                       "counts": dict(counts), "candidate_vs": changes, "observations": pairs})
    return {"schema_version": 1, "suite_sha256": suites.pop(), "files": identities,
            "cohorts": report, "expected_per_variant": len(cases) * repeats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--case", action="append", help="restrict to a preselected case, repeatable")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    try:
        available = {case["id"] for case in load_suite(Path(__file__).resolve().parents[1])["cases"]}
        cases = set(args.case or available)
        if not cases <= available:
            raise EvaluationError("Unknown case selection")
        result = compare(args.runs, cases, args.repeats)
        print(json.dumps(result, indent=2, sort_keys=True))
        if args.require_complete and any(
            count["paired"] < result["expected_per_variant"]
            for group in result["cohorts"] for count in group["candidate_vs"].values()
        ):
            return 1
    except (KeyError, ValueError, OSError, TypeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
