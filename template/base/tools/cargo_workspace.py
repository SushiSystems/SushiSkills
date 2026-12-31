# cargo_workspace.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the packages of the repository's Cargo workspace."""

from __future__ import annotations

import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tools.text_files import read_text

K_MANIFEST = "Cargo.toml"


@dataclass(frozen=True, slots=True)
class Package:
    """Holds one package: its folder from the root, its manifest's path and its content."""

    folder: str
    manifest: str
    text: str
    table: dict[str, Any]


def read_packages(root: Path) -> list[Package]:
    """Returns the root package and every workspace member, or nothing without a Cargo.toml."""
    if not (root / K_MANIFEST).is_file():
        return []
    top = tomllib.loads(read_text(root / K_MANIFEST))
    folders = ["."] if "package" in top else []
    folders += _members(root, top.get("workspace", {}))
    return [_read_package(root, folder) for folder in dict.fromkeys(folders)]


def _members(root: Path, workspace: dict[str, Any]) -> Iterator[str]:
    """Yields the folder of each member a `members` entry or pattern names."""
    excluded = {folder.rstrip("/") for folder in workspace.get("exclude", [])}
    for pattern in workspace.get("members", []):
        if pattern == ".":
            continue
        for path in sorted(root.glob(pattern)):
            folder = path.relative_to(root).as_posix()
            if folder not in excluded and (path / K_MANIFEST).is_file():
                yield folder


def _read_package(root: Path, folder: str) -> Package:
    """Returns the package of one folder."""
    key = K_MANIFEST if folder == "." else f"{folder}/{K_MANIFEST}"
    text = read_text(root / key)
    return Package(folder, key, text, tomllib.loads(text))
