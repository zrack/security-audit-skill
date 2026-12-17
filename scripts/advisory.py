#!/usr/bin/env python3
"""Describe one supplied change without promoting history, uploading data or blocking a merge."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from change_plan import LocalGit, SCHEMA
from findings import encode, load, replay, transition, validate


def summarize(args):
    """Fail closed on coverage, while keeping every review outcome advisory."""
    result = {"advisory": True, "status": "incomplete", "reasons": []}
    reasons = result["reasons"]
    try:
        packet = load(args.change)
        validate(packet, load(SCHEMA), "change")
        for key in ("repository", "scope", "base", "head"):
            if packet[key] != getattr(args, key):
                reasons.append(key + "-mismatch")
        if packet["base"] == packet["head"]:
            reasons.append("identical-revisions")
        if reasons:
            return result
        paths = []
        for change in packet["changes"]:
            paths.extend(change.values())
        if not paths or len(paths) != len(set(paths)) or any(
                part in {"", ".", ".."} for path in paths for part in path.split("/")):
            reasons.append("invalid-change-inventory")
            return result
        if args.git is not None:
            try:
                actual = LocalGit(args.git, 15).changes(args.base, args.head)
            except (OSError, ValueError, StopIteration, subprocess.SubprocessError):
                reasons.append("git-comparison-unavailable")
                return result
            if sorted(actual, key=lambda row: row["path"]) != sorted(
                    packet["changes"], key=lambda row: row["path"]):
                reasons.append("changed-paths-mismatch")
                return result
        result.update(comparison="local-git" if args.git else "supplied",
                      changed=len(packet["changes"]), durationSeconds=packet["durationSeconds"],
                      budgetSeconds=packet["budgetSeconds"])
        if packet["durationSeconds"] > packet["budgetSeconds"]:
            reasons.append("over-budget")
        if packet["status"] != "completed":
            reasons.append(packet["status"])
        for key in ("callers", "tests", "omitted", "expand", "skipped"):
            result[key] = len(packet[key])
        for key in ("omitted", "expand", "skipped"):
            if packet[key]:
                reasons.append(key)
        for key in ("callers", "tests"):
            if not packet[key]:
                reasons.append("missing-" + key)
        if not args.summary_only:
            result["context"] = {key: packet[key] for key in
                                 ("changes", "callers", "tests", "omitted", "expand", "skipped")}
        prior, state = replay(args.history)
        if args.accepted != (prior["reviewHash"] if prior else "empty"):
            reasons.append("stale-baseline")
            return result
        if prior and prior["revision"] != args.base:
            reasons.append("baseline-revision-mismatch")
            return result
        if not args.review or not packet["reviewHash"]:
            reasons.append("missing-review")
            return result
        review = load(args.review)
        if sha256(encode(review)).hexdigest() != packet["reviewHash"]:
            reasons.append("review-digest-mismatch")
            return result
        if not isinstance(review, dict) or (review.get("revision"), review.get("repository"),
                                            review.get("scope")) != (args.head, args.repository, args.scope):
            reasons.append("review-target-mismatch")
            return result
        files, updated = transition(review, prior, state, prior["sequence"] + 1 if prior else 1)
        summary = files["summary.json"]
        changes = files["changes.json"]
        result.update(counts=summary["counts"], open=sum(v["status"] != "resolved" for v in updated.values()))
        if review["coverage"] != "complete":
            reasons.append("incomplete-review")
        if changes["unverified"]:
            reasons.append("unverified")
        # History alone cannot tell when a newly observed issue first existed.
        origins = {item["id"]: item["origin"] for item in packet["origins"]}
        if len(origins) != len(packet["origins"]) or set(origins) != set(changes["new"]):
            reasons.append("unmatched-origins")
            return result
        if "unknown" in origins.values():
            reasons.append("unknown-origin")
        counts = Counter(origins.values())
        result["newByOrigin"] = {key: counts[key] for key in ("introduced", "pre-existing", "unknown")}
        follow_up = packet.get("followUp", [])
        tracked = {entry["id"] for entry in follow_up}
        if len(tracked) != len(follow_up) or not tracked <= {item["id"] for item in review["findings"]}:
            reasons.append("invalid-follow-up")
        if not set(changes["reopened"]) <= tracked:
            reasons.append("missing-follow-up")
        controls = packet.get("controls", [])
        if len({c["requirement"] for c in controls}) != len(controls):
            reasons.append("duplicate-control")
        if any(c["coverage"] != "checked" for c in controls):
            reasons.append("control-gap")
        if not args.summary_only:
            result["context"].update(origins=packet["origins"], followUp=follow_up, controls=controls)
        if not reasons:
            result["status"] = "attention" if result["open"] else "reviewed"
    except (OSError, ValueError, RecursionError):
        reasons.append("invalid-input-or-history")
    return result


def markdown(result):
    """Render only known statuses, fixed reason codes and counts, even for a private result."""
    lines = ["### Change review · " + result["status"], "", "Advisory only. Merge policy is unchanged.", ""]
    if "newByOrigin" in result:
        origins = result["newByOrigin"]
        lines.extend(["| Open | Introduced | Pre-existing | Unknown origin |",
                      "| ---: | ---: | ---: | ---: |",
                      f"| {result['open']} | {origins['introduced']} | {origins['pre-existing']} "
                      f"| {origins['unknown']} |", "",
                      "Origin counts cover first observations only.", ""])
    if "durationSeconds" in result:
        lines.extend([f"Reviewed range · {result['changed']} change entries · "
                      f"{result['skipped']} skipped items · "
                      f"{result['durationSeconds']} of {result['budgetSeconds']} seconds", ""])
    if result["reasons"]:
        lines.extend(["Check " + ", ".join(result["reasons"]) + ".", "",
                      "Review the missing evidence manually against the intended base and head.", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("change", type=Path)
    parser.add_argument("--review", type=Path, help="Optional private v1 or v2 review for the head")
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--accepted", required=True, help="Protected digest or explicit 'empty' for a new series")
    for field in ("repository", "scope", "base", "head"):
        parser.add_argument("--" + field, required=True, help="Independently expected " + field)
    parser.add_argument("--git", type=Path, help="Check both commits and changed paths in a trusted local clone")
    parser.add_argument("--summary-only", action="store_true", help="Exclude private paths and free text")
    parser.add_argument("--markdown", action="store_true", help="Print the summary only as a Markdown table")
    args = parser.parse_args()
    args.summary_only = args.summary_only or args.markdown
    result = summarize(args)
    if result["status"] == "incomplete":
        result["next"] = "Review the missing evidence manually against the intended base and head."
    sys.stdout.buffer.write(markdown(result).encode() if args.markdown else encode(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
