#!/usr/bin/env python3
"""Switch one copied installation between two verified source trees. Preview by default."""

import argparse
import os
from pathlib import Path
import stat

from install import (InstallError, SKILL_NAME, TARGET_PATHS, _check_parents, _identical,
                     _source_files, install)

ROOT = Path(__file__).resolve().parents[1]


def payload(root):
    source, files = _source_files(root)
    license_file = source / "LICENSE"
    if (license_file.is_symlink() or not license_file.is_file()
            or license_file.read_bytes() != files[Path("LICENSE")]):
        raise InstallError("Portable license must match the source license")
    return files


def switch(base, target, previous, requested, backup, *, apply=False):
    """Use trusted, idle directories on one volume and never replace an unknown copy."""
    base = base.expanduser().resolve(strict=True)
    previous = previous.expanduser().resolve(strict=True)
    requested = requested.expanduser().resolve(strict=True)
    destination = base / TARGET_PATHS[target] / SKILL_NAME
    _check_parents(base, destination)
    expected, wanted = payload(previous), payload(requested)
    if (destination.is_symlink() or not destination.is_dir()
            or destination.resolve() != destination):
        raise InstallError("Select an existing ordinary installation. Manage source links separately")
    for item in [destination, *destination.parents[:2]]:
        if getattr(item.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise InstallError("Redirected installation")
    if not _identical(destination, expected):
        raise InstallError("Installed files differ from --from-source. Preserve local changes first")
    if wanted == expected:
        return "unchanged"

    backup = backup.expanduser()
    parent = backup.parent.resolve(strict=True)
    reserved = {path.as_posix().casefold() for path in TARGET_PATHS.values()}
    nested = any("/".join(p.parts[-2:]).casefold() in reserved
                 for p in [parent / backup.name, parent, *parent.parents])
    if (os.path.lexists(backup) or not parent.is_dir()
            or parent.stat().st_dev != destination.stat().st_dev
            or nested
            or any(tree.is_relative_to(destination) for tree in (previous, requested))):
        raise InstallError("Choose a fresh backup outside host skill folders on the same volume")
    if not apply:
        return "would-switch"

    backup.mkdir(mode=0o700)
    saved = backup / SKILL_NAME
    destination.rename(saved)
    try:
        if not _identical(saved, expected):
            raise InstallError("Installation changed during backup")
        result, = install(requested, project=base, target=target)
        if result.status != "installed" or not _identical(destination, wanted):
            raise InstallError("New copy could not be confirmed")
    except BaseException as error:
        if os.path.lexists(destination):
            raise InstallError(f"Destination occupied. Inspect it and the backup at {saved}") from error
        try:
            saved.rename(destination)
        except OSError as failure:
            raise InstallError(f"Restore the saved installation from {saved}") from failure
        raise
    return "switched"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", type=Path, help="defaults to personal installation")
    parser.add_argument("--target", choices=tuple(TARGET_PATHS), required=True)
    parser.add_argument("--from-source", required=True, type=Path)
    parser.add_argument("--to-source", type=Path, default=ROOT)
    parser.add_argument("--backup", type=Path, required=True, help="new directory on the same volume")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(switch(args.project or Path.home(), args.target, args.from_source,
                     args.to_source, args.backup, apply=args.apply))
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
