# manifest.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Records what init wrote into a repository, so that an update knows what it may replace."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

K_MANIFEST = "tools/init_manifest.json"


@dataclass(frozen=True, slots=True)
class Manifest:
    """Holds the source commit, the choices and the digest of each upstream-owned file."""

    commit: str
    languages: tuple[str, ...]
    files: Mapping[str, str]


def digest(data: bytes) -> str:
    """Returns the digest of a file, the same for LF and CRLF checkouts."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def read_manifest(root: Path) -> Manifest | None:
    """Returns the manifest of a repository, or None when it has none."""
    path = root / K_MANIFEST
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return Manifest(data["commit"], tuple(data["languages"]), data["files"])


def write_manifest(root: Path, manifest: Manifest) -> None:
    """Writes the manifest of a repository."""
    data = {
        "commit": manifest.commit,
        "languages": list(manifest.languages),
        "files": dict(sorted(manifest.files.items())),
    }
    path = root / K_MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
