# check_layering.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that no file imports across a module boundary the project forbids."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.settings import read_list

K_IMPORTS = {
    (".py",): re.compile(r"^\s*(?:from|import)\s+([\w.]+)"),
    (".hpp", ".h", ".cpp", ".cc"): re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]'),
    (".ts", ".tsx"): re.compile(r"""^\s*(?:import|export)\b.*\bfrom\s+['"]([^'"]+)['"]"""),
    (".rs",): re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?use\s+([\w:]+)"),
}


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
        Boundary(str(row["folder"]).strip("/"), tuple(row.get("forbid", [])))
        for row in read_list(root, "layering")
    ]


def rule_boundary(key: str, lines: Sequence[str], boundaries: Sequence[Boundary]) -> Iterator[str]:
    """Yields a finding for each import of a file that a boundary on its folder forbids."""
    pattern = next((regex for suffixes, regex in K_IMPORTS.items() if key.endswith(suffixes)), None)
    if pattern is None:
        return
    for boundary in boundaries:
        if not is_under(key, boundary.folder):
            continue
        for number, line in enumerate(lines, 1):
            match = pattern.match(line)
            prefix = boundary.refuses(match[1]) if match else ""
            if prefix:
                message = f"{boundary.folder} may not import {prefix} ({match[1]})"
                yield format_finding(key, number, "rule_boundary", message)


def check_layering(root: Path) -> list[str]:
    """Returns the findings over every source file under a bounded folder."""
    boundaries = read_boundaries(root)
    if not boundaries:
        return []
    suffixes = tuple(suffix for group in K_IMPORTS for suffix in group)
    return [
        finding
        for key in list_files(root, suffixes)
        for finding in rule_boundary(
            key, (root / key).read_text(encoding="utf-8").splitlines(), boundaries
        )
    ]
