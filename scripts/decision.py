#!/usr/bin/env python3
"""Compare a candidate with an independently pinned history. Never append or upload."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys
from urllib.parse import quote

from findings import LEVELS, check, encode, fingerprint, load, replay, transition


def _replacement(review, digest):
    """Build a separate SARIF category. Only source locations carry reviewed text."""
    results = []
    namespace = fingerprint(review["repository"], review["scope"])
    for item in review["findings"]:
        results.append({
            "ruleId": "security-audit-" + fingerprint(item["ruleId"]),
            "level": LEVELS[item["severity"]],
            "message": {"text": "Review the corresponding finding in the private Security Audit history."},
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": quote(item["path"], safe="/")},
                "region": {"startLine": item["line"]},
            }}],
            "partialFingerprints": {"securityAuditId/v1": fingerprint(
                review["repository"], review["scope"], item["ruleId"], item["id"])},
            "properties": {"severity": item["severity"]},
        })
    return {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [{
            "tool": {"driver": {"name": "Security Audit", "version": "0.8.1"}},
            "automationDetails": {"id": f"security-audit-minimal/{namespace}/"},
            "properties": {"reviewHash": digest, "revision": review["revision"]},
            "results": results,
        }],
    }


def compare(review, history, accepted, repository, scope, revision):
    """Reject stale pins and wrong targets before deriving a decision."""
    check(review)
    for field, expected in (("repository", repository), ("scope", scope), ("revision", revision)):
        if review[field] != expected:
            raise ValueError(f"Unexpected candidate {field}")
    prior, state = replay(history)
    if accepted != (prior["reviewHash"] if prior else "empty"):
        raise ValueError("Accepted digest does not match verified history tip")
    files, updated = transition(review, prior, state, prior["sequence"] + 1 if prior else 1)
    summary = files["summary.json"]
    counts = summary["counts"]
    reasons = [] if review["coverage"] == "complete" else [review["coverage"]]
    if counts["unverified"]:
        reasons.append("unverified")
    regression = any(counts[key] for key in ("new", "reopened", "escalated"))
    decision = "regression" if regression else "no-new-regression"
    return {
        "accepted": accepted,
        "candidate": summary["reviewHash"],
        "revision": review["revision"],
        "coverage": review["coverage"],
        "counts": counts,
        "open": sum(item["status"] != "resolved" for item in updated.values()),
        "decision": "incomplete" if reasons else decision,
        "replacementEligible": not reasons,
        "reasons": reasons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("review", type=Path)
    parser.add_argument("--history", required=True, type=Path)
    parser.add_argument("--accepted", required=True, help="Trusted review digest or 'empty' for a new history")
    for name in ("repository", "scope", "revision"):
        parser.add_argument("--" + name, required=True, help=f"Independently expected {name}")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview-sarif", action="store_true", help="Include private preview with source locations")
    mode.add_argument("--approved-sarif", metavar="SHA256", help="Emit only the exact approved preview")
    args = parser.parse_args()
    try:
        review = load(args.review)
        report = compare(review, args.history, args.accepted, args.repository, args.scope, args.revision)
        if args.preview_sarif or args.approved_sarif is not None:
            if report["replacementEligible"]:
                preview = _replacement(review, report["candidate"])
                payload = encode(preview)
                digest = sha256(payload).hexdigest()
                if args.approved_sarif is not None:
                    if args.approved_sarif != digest:
                        raise ValueError("Approval digest does not match this replacement")
                    sys.stdout.buffer.write(payload)
                    return 0
                report.update(sarif=preview, approvalDigest=digest)
            elif args.approved_sarif is not None:
                raise ValueError("Replacement withheld due to incomplete or unverified evidence")
        sys.stdout.buffer.write(encode(report))
        return {"incomplete": 2, "regression": 3, "no-new-regression": 0}[report["decision"]]
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
