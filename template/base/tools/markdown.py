# markdown.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the parts of a Markdown page the checks need: its lines, its links and its table cells."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence

K_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
K_LINK = re.compile(r"\]\(([^)\s]+)\)")
K_INLINE_CODE = re.compile(r"`[^`]*`")


def body_lines(lines: Sequence[str]) -> Iterator[tuple[int, str]]:
    """Yields the number and text of each line outside fenced blocks."""
    fence = ""
    for number, line in enumerate(lines, 1):
        match = K_FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not line.strip(" \t" + fence[0]):
                fence = ""
        elif match:
            fence = match[1]
        else:
            yield number, line


def relative_links(lines: Sequence[str]) -> Iterator[tuple[int, str]]:
    """Yields the line and target of each link outside code that names a file of the repository."""
    for number, line in body_lines(lines):
        for target in K_LINK.findall(K_INLINE_CODE.sub("", line)):
            if "://" not in target and not target.startswith(("#", "mailto:")):
                yield number, target.split("#")[0]


def table_cells(line: str) -> tuple[str, ...]:
    """Returns the trimmed cells of a table row."""
    return tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
