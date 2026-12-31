# check_layering.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that no file imports across a module boundary the project forbids."""

from __future__ import annotations

from collections.abc import Collection, Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.imports import K_READERS, read_imports
from tools.repository_files import is_under, list_files, normal_path
from tools.settings import read_list
from tools.text_files import read_text


@dataclass(frozen=True, slots=True)
class Boundary:
    """Holds one `[[layering]]` row: a folder and the import prefixes its files may not use."""

    folder: str
    forbidden: tuple[str, ...]

    def refuses(self, imported: str) -> str:
        """Returns the forbidden prefix an import falls under, or an empty string."""
        for prefix in self.forbidden:
            stem = prefix.rstrip("./:")
            if imported == stem or imported.startswith((stem + ".", stem + "/", stem + "::")):
                return prefix
        return ""


def read_boundaries(root: Path) -> list[Boundary]:
    """Returns the boundaries `[[layering]]` sets in the settings."""
    return [
        Boundary(normal_path(str(row["folder"])), tuple(row.get("forbid", [])))
        for row in read_list(root, "layering")
    ]


def package_of(key: str, keys: Collection[str]) -> str:
    """Returns the dotted package of a Python file: the folders above it that hold `__init__.py`."""
    parts = key.split("/")[:-1]
    start = len(parts)
    while start and "/".join([*parts[:start], "__init__.py"]) in keys:
        start -= 1
    return ".".join(parts[start:])


def rule_boundary(
    key: str, imports: Iterable[tuple[int, str]], boundaries: Sequence[Boundary]
) -> Iterator[str]:
    """Yields one finding for each line of a file that crosses a boundary on its folder."""
    reported: set[tuple[int, str]] = set()
    own = [boundary for boundary in boundaries if is_under(key, boundary.folder)]
    for number, imported in imports:
        for boundary in own:
            prefix = boundary.refuses(imported)
            if prefix and (number, prefix) not in reported:
                reported.add((number, prefix))
                message = f"{boundary.folder} may not import {prefix} ({imported})"
                yield format_finding(key, number, "rule_boundary", message)


def check_layering(root: Path) -> list[str]:
    """Returns the findings over every source file under a bounded folder."""
    boundaries = read_boundaries(root)
    if not boundaries:
        return []
    keys = list_files(root, tuple(suffix for group in K_READERS for suffix in group))
    present = frozenset(keys)
    return [
        finding
        for key in keys
        if any(is_under(key, boundary.folder) for boundary in boundaries)
        for finding in rule_boundary(
            key,
            read_imports(key, read_text(root / key), package_of(key, present)),
            boundaries,
        )
    ]
