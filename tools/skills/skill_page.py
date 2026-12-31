# skill_page.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the parts of a Markdown page the skill checks need: its headings, its sections and its code blocks."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

K_HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")
K_FENCE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)")


@dataclass(frozen=True, slots=True)
class Section:
    """Holds one heading, its level, its line and whether text stands before the next heading."""

    level: int
    title: str
    line: int
    has_text: bool


@dataclass(frozen=True, slots=True)
class Block:
    """Holds one fenced block: its language, its first line of code and the code."""

    language: str
    line: int
    code: str


def blocks_of(text: str) -> Iterator[Block]:
    """Yields each fenced block of a page; a block nobody closes runs to the end."""
    fence, language, first, code = "", "", 0, []
    for number, line in enumerate(text.splitlines(), start=1):
        match = K_FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2]:
                yield Block(language, first, "\n".join(code))
                fence = ""
            else:
                code.append(line)
        elif match:
            fence, language, first, code = match[1], match[2].lower(), number + 1, []
    if fence:
        yield Block(language, first, "\n".join(code))


def sections_of(text: str) -> list[Section]:
    """Returns the headings of a page, those inside a fenced block left out."""
    lines = text.splitlines()
    fenced = {
        number
        for block in blocks_of(text)
        for number in range(block.line, block.line + len(block.code.splitlines()))
    }
    marks = [(number, K_HEADING.match(line)) for number, line in enumerate(lines, start=1)]
    found = [(number, match) for number, match in marks if match and number not in fenced]
    ends = [number for number, _ in found[1:]] + [len(lines) + 1]
    return [
        Section(len(match[1]), match[2], number, any(line.strip() for line in lines[number:end - 1]))
        for (number, match), end in zip(found, ends)
    ]
