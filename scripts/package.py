#!/usr/bin/env python3
"""Build a reproducible ZIP containing only the portable skill and MIT license."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import os
import sys
import tempfile
import zipfile


PORTABLE_FILES = ("SKILL.md", "agents/openai.yaml", "LICENSE")


def regular_source(path: Path, repository: Path) -> None:
    current = repository
    for part in path.relative_to(repository).parts:
        current /= part
        if current.is_symlink() or current.resolve() != current:
            raise ValueError("Package sources must not use symbolic links or redirects")
    if not path.is_file():
        raise ValueError(f"Missing regular package source: {path}")


def output_directory(root: Path) -> Path:
    directory = root / "dist"
    if directory.is_symlink() or directory.resolve() != directory or (
        directory.exists() and not directory.is_dir()
    ):
        raise ValueError("Release output must be a regular directory")
    return directory


def build_package(repository: Path) -> Path:
    root = repository.resolve()
    source = root / "skills/security-audit"
    payload: dict[str, bytes] = {}
    for relative in PORTABLE_FILES:
        path = source / relative
        regular_source(path, root)
        payload[relative] = path.read_bytes()
    license_path = root / "LICENSE"
    regular_source(license_path, root)
    if payload["LICENSE"] != license_path.read_bytes():
        raise ValueError("Portable and root licenses must match")

    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in sorted(payload):
            entry = zipfile.ZipInfo(f"security-audit/{relative}", date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, payload[relative])
    destination = output_directory(root) / "security-audit.zip"
    destination.parent.mkdir(exist_ok=True)
    if destination.is_symlink() or (destination.exists() and not destination.is_file()):
        raise ValueError("Archive output must be a regular file")
    output = tempfile.NamedTemporaryFile(dir=destination.parent, delete=False)
    temporary = Path(output.name)
    try:
        with output:
            output.write(buffer.getvalue())
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


def main() -> int:
    try:
        destination = build_package(Path(__file__).resolve().parents[1])
    except (OSError, ValueError) as error:
        print(f"Packaging failed: {error}", file=sys.stderr)
        return 1
    print(f"Created {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
