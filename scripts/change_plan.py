#!/usr/bin/env python3
"""Prepare a private, incomplete change packet from two local Git commits."""

import argparse
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import time

from findings import SCHEMAS, encode, load, validate

SCHEMA = SCHEMAS / "change-v1.schema.json"


class LocalGit:
    """Use a trusted checkout. No shell, checkout, fetching, submodule traversal or text conversion."""

    def __init__(self, root, budget):
        self.root = root
        self.deadline = time.monotonic() + budget
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1",
                        GIT_ALLOW_PROTOCOL="", GIT_OPTIONAL_LOCKS="0")

    def run(self, *args, grep=False):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Local change budget exceeded")
        result = subprocess.run(["git", "-C", str(self.root), *args], env=self.env, timeout=remaining,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if grep and result.returncode == 1:
            return b""
        result.check_returncode()
        if len(result.stdout) > 4 * 1024 * 1024:
            raise ValueError("Oversized Git inventory")
        return result.stdout

    def changes(self, base, head):
        for revision in (base, head):
            if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", revision):
                raise ValueError("Use full lowercase commit IDs")
            if self.run("rev-parse", "--verify", revision).strip() != revision.encode():
                raise ValueError("Ambiguous commit")
            if self.run("cat-file", "-t", revision).strip() != b"commit":
                raise ValueError("Expected commit objects")
        raw = self.run("diff", "--no-ext-diff", "--no-textconv", "--find-renames=50%", "-l200",
                       "--ignore-submodules=none", "--name-status", "-z", base, head, "--")
        entries = iter(raw.decode("utf-8").split("\0")[:-1])
        changes = []
        for status in entries:
            item = {}
            if status.startswith("R"):
                item["previousPath"] = next(entries)
            item["path"] = next(entries)
            changes.append(item)
        return changes

    def hints(self, changes, head):
        # File stem matches are leads. A reference can be a comment or an unrelated use.
        names = {PurePosixPath(p).stem for item in changes for p in item.values()}
        terms = sorted(n for n in names if re.fullmatch(r"[a-zA-Z0-9_-]{3,80}", n))
        selectors = [arg for name in terms[:24] for arg in ("-e", name)]
        changed = {item["path"] for item in changes}
        candidates = set()
        if selectors:
            raw = self.run("grep", "--no-textconv", "--threads=1", "-I", "-l", "-z", "-F", "-w",
                           *selectors, head, "--", grep=True)
            candidates = {p.removeprefix(head + ":") for p in raw.decode().split("\0") if p}
        tests = {p for p in candidates | changed if re.search(
            r"(^|[/_.-])(tests?|specs?|__tests__)([/_.-]|$)", p, re.I)}
        callers = candidates - changed - tests
        skipped = []
        if len(terms) < len(names) or len(terms) > 24:
            skipped.append("Some filenames were unsuitable for the 24-term reference search.")
        if len(tests) > 50 or len(callers) > 50:
            skipped.append("Only the first 50 paths per group are shown.")
        return sorted(callers)[:50], sorted(tests)[:50], skipped


def plan(root, base, head, repository, scope, budget):
    schema = load(SCHEMA)
    for field, value in (("repository", repository), ("scope", scope), ("budgetSeconds", budget)):
        validate(value, schema["properties"][field], field)
    started = time.monotonic()
    git = LocalGit(root, budget)
    changes = git.changes(base, head)
    if not changes or len(changes) > 2000:
        raise ValueError("Empty or oversized change. Choose a narrower, nonempty range.")
    try:
        callers, tests, skipped = git.hints(changes, head)
    except (OSError, ValueError, subprocess.SubprocessError):
        callers, tests, skipped = [], [], ["Reference search incomplete. Inspect callers and tests manually."]
    packet = dict(schemaVersion=1, repository=repository, scope=scope, base=base, head=head,
                  reviewHash=None, status="partial", budgetSeconds=budget,
                  durationSeconds=round(time.monotonic() - started), changes=changes,
                  callers=callers, tests=tests, skipped=skipped, omitted=[], origins=[],
                  expand=["Confirm filename matches, indirect callers and relevant tests before review."])
    validate(packet, schema, "change")
    return packet


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--git", required=True, type=Path)
    for key in ("base", "head", "repository", "scope"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--budget-seconds", type=int, default=60)
    args = parser.parse_args()
    try:
        packet = plan(args.git, args.base, args.head, args.repository, args.scope, args.budget_seconds)
    except (OSError, ValueError, StopIteration, subprocess.SubprocessError):
        packet = {"advisory": True, "status": "incomplete",
                  "next": "Check both local commits, time budget and range. Review the change manually."}
    sys.stdout.buffer.write(encode(packet))


if __name__ == "__main__":
    main()
