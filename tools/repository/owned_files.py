# owned_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Replaces and deletes the files init owns in a repository, and refuses to touch any other."""

from __future__ import annotations

import posixpath
from collections.abc import Mapping
from pathlib import Path

from manifest import K_MANIFEST, digest

#: Files under skills/ or tools/ that become the project's own.
K_PROJECT_OWNED = frozenset({"tools/steps.toml", "tools/README.md"})


class InitError(Exception):
    """Reports a request that init refuses."""


def is_upstream_owned(key: str) -> bool:
    """Returns whether an update replaces the file."""
    return key not in K_PROJECT_OWNED and key.startswith(("skills/", "tools/"))


def replace_owned(
    target: Path, recorded: Mapping[str, str], planned: Mapping[str, bytes]
) -> dict[str, bytes]:
    """Writes the planned files init owns, deletes the recorded ones it dropped, returns the written.

    Args:
        recorded: The digest of each file init wrote before, by its path in the target.

    Raises:
        InitError: a recorded path is none init owns, or a file was edited since init wrote it.
            Nothing is written or deleted then.
    """
    foreign = sorted(key for key in recorded if not _is_owned_path(target, key))
    if foreign:
        raise InitError(f"{K_MANIFEST} names what init does not own: {', '.join(foreign)}")
    files = {key: data for key, data in planned.items() if is_upstream_owned(key)}
    edited = sorted(
        key
        for key in {*recorded, *files}
        if _is_edited(target / key, recorded.get(key), files.get(key))
    )
    if edited:
        raise InitError(f"edited since init, move or restore: {', '.join(edited)}")
    for key in set(recorded) - set(files):
        (target / key).unlink(missing_ok=True)
    write_files(target, files)
    return files


def write_files(target: Path, files: Mapping[str, bytes]) -> None:
    """Writes each file under the target."""
    for key, data in files.items():
        path = target / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if key.startswith("tools/hooks/"):
            path.chmod(0o755)


def _is_owned_path(target: Path, key: str) -> bool:
    """Returns whether a recorded path names a file init owns, inside the target."""
    inside = (target / key).resolve().is_relative_to(target.resolve())
    return inside and posixpath.normpath(key) == key and is_upstream_owned(key)


def _is_edited(path: Path, recorded: str | None, planned: bytes | None) -> bool:
    """Returns whether a file holds something neither init wrote nor would write."""
    if not path.is_file():
        return False
    current = digest(path.read_bytes())
    return current != recorded and (planned is None or current != digest(planned))
