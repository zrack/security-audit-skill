#!/usr/bin/env python3
"""Run the public v1 compatibility drill in temporary directories, offline."""

import argparse
from hashlib import sha256
from io import BytesIO
import platform
from pathlib import Path
import tempfile
import zipfile
import zlib

from findings import encode, load, record
from install import TARGET_PATHS, install
from recover import recover
from upgrade import ROOT, payload, switch

# Digests of the ten v0.7.0 installation files, hashed in POSIX path order.
PREVIOUS = "4519d815cbf224fc218d01471775f3ead301192e9c4b616e2e1883abaa9f4ac8"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rebuild(root, archive):
    """Independent of package.py. Derive the inventory from the actual tree."""
    source = root / "skills/security-audit"
    paths = sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file())
    require(len(paths) == 10, "Expected ten portable files")
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as output:
        for name in paths:
            path = source / name
            require(path.resolve() == path, "Redirected portable file")
            entry = zipfile.ZipInfo("security-audit/" + name, (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            output.writestr(entry, path.read_bytes(), zipfile.ZIP_DEFLATED, compresslevel=6)
    data = buffer.getvalue()
    require(data == archive.read_bytes(), "Rebuild mismatch. Check source, Python and zlib versions")
    return sha256(data).hexdigest()


def tree(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def exercise(root, previous, work):
    old, new = payload(previous), payload(root)
    require(old != new, "Use a different portable version for the rollback drill")
    fresh, project = work / "fresh", work / "upgrade"
    fresh.mkdir()
    project.mkdir()
    for source, base in ((root, fresh), (previous, project)):
        require(all(r.status == "installed" for r in install(source, project=base)), "Install failed")
        require(all(r.status == "unchanged" for r in install(source, project=base)), "Repeat install changed")

    history, snapshot, restored = [work / name for name in ("history", "snapshot", "restored")]
    legacy = load(root / "examples/review-v1.json")
    first = record(legacy, history, apply=True)["summary.json"]["reviewHash"]
    original = tree(history)
    current = load(root / "examples/review-v2.json")
    current["previous"] = first
    pin = record(current, history, apply=True)["summary.json"]["reviewHash"]
    evidence = tree(history)
    require(original.items() <= evidence.items(), "Legacy record changed")
    identity = (pin, current["repository"], current["scope"])
    recover(history, *identity, snapshot, apply=True)
    recover(snapshot, *identity, restored, apply=True)
    for target, path in TARGET_PATHS.items():
        location = project / path / "security-audit"
        require(tree(fresh / path / "security-audit") == new, "Fresh copy mismatch")
        for label, before, after, expected in (
            ("upgrade", previous, root, new), ("rollback", root, previous, old)
        ):
            backup = work / f"{label}-{target}"
            args = (project, target, before, after, backup)
            require(switch(*args) == "would-switch" and not backup.exists(), "Preview failed")
            require(switch(*args, apply=True) == "switched", "Switch failed")
            require(tree(location) == expected, "Installation differs")
            require(tree(backup / "security-audit") == payload(before), "Backup differs")
            require(tree(history) == tree(snapshot) == tree(restored) == evidence, "Evidence changed")
    return pin


def rehearse(previous, archive):
    previous = previous.resolve(strict=True)
    files = payload(previous)
    ordered = sorted(files, key=lambda p: p.as_posix())
    digest = sha256(b"".join(sha256(files[p]).digest() for p in ordered)).hexdigest()
    require(digest == PREVIOUS, "Expected the public v0.7.0 instructions")
    rebuilt = rebuild(ROOT, archive)
    with tempfile.TemporaryDirectory() as tmp:
        pin = exercise(ROOT, previous, Path(tmp).resolve())
    return {"result": "passed", "platform": platform.system(), "python": platform.python_version(),
            "zlib": zlib.ZLIB_RUNTIME_VERSION, "archiveSha256": rebuilt, "previous": "v0.7.0",
            "targets": sorted(TARGET_PATHS), "fixtureReviewHash": pin,
            "checks": ["rebuild", "install", "repeat", "upgrade", "restore", "rollback", "replay"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--previous", type=Path, required=True, help="public v0.7.0 source root")
    parser.add_argument("--archive", type=Path, required=True, help="verified v1.0.0 portable ZIP")
    args = parser.parse_args()
    try:
        print(encode(rehearse(args.previous, args.archive)).decode(), end="")
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
