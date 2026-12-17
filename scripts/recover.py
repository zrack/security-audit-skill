#!/usr/bin/env python3
"""Verify an accepted history, optionally copying it to a fresh private directory."""

import argparse
from pathlib import Path
import os
import stat

from findings import encode, fingerprint, replay


def check_history(history, accepted, repository, scope):
    # Check redirects before replay opens any file, including Windows junctions.
    def regular(path, directory):
        info = path.lstat()
        if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not (stat.S_ISDIR if directory else stat.S_ISREG)(info.st_mode)):
            raise ValueError("Expected ordinary directories and regular history files")

    regular(history, True)
    for folder in history.iterdir():
        regular(folder, True)
        for item in folder.iterdir():
            regular(item, False)
    summary, _ = replay(history)
    if not summary or summary["reviewHash"] != accepted:
        raise ValueError("Missing history or incorrect accepted digest")
    if (summary["repository"] != repository
            or summary["scopeHash"] != fingerprint(repository, scope)):
        raise ValueError("Unexpected repository or scope")
    return summary


def recover(history, accepted, repository, scope, destination=None, *, apply=False):
    """Require a quiescent history and operator-controlled parent directories."""
    def verify(path):
        return check_history(path, accepted, repository, scope)

    summary = verify(history)
    result = {"reviewHash": accepted, "records": summary["sequence"], "status": "verified"}
    if destination is None:
        if apply:
            raise ValueError("Specify a new destination with --to")
        return result

    parent = destination.parent.resolve(strict=True)
    if not parent.is_dir() or os.path.lexists(destination) or parent.is_relative_to(history.resolve()):
        raise ValueError("Choose an unused path outside the source history")
    if not apply:
        return dict(result, status="would-copy")

    # Reserve exclusively. Never merge, replace or clean up someone else's files.
    destination.mkdir(mode=0o700)
    try:
        for folder in sorted(history.iterdir()):
            target = destination / folder.name
            target.mkdir(mode=0o700)
            for item in folder.iterdir():
                with (target / item.name).open("xb") as out:
                    out.write(item.read_bytes())
        verify(destination)
        verify(history)
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError("Copy unconfirmed. Isolate the destination and retry at a fresh path") from error
    return dict(result, status="copied-and-verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--history", required=True, type=Path)
    parser.add_argument("--accepted", required=True, help="independently retained reviewHash")
    parser.add_argument("--repository", required=True)
    parser.add_argument("--scope", required=True)
    parser.add_argument("--to", type=Path, help="unused snapshot or restore path")
    parser.add_argument("--apply", action="store_true", help="create and verify the copy")
    args = parser.parse_args()
    try:
        result = recover(args.history, args.accepted, args.repository, args.scope,
                         args.to, apply=args.apply)
    except (OSError, ValueError, RecursionError, RuntimeError) as error:
        parser.error(str(error))
    print(encode(result).decode(), end="")


if __name__ == "__main__":
    main()
