# check_language_slots.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each language pack answers the eight slots, each under its heading and none empty.

Usage: python tools/skills/check_language_slots.py [repository root] [--report] [--rule NAME]
"""

from __future__ import annotations

import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from registry import read_registry  # noqa: E402
from skill_page import Section, sections_of  # noqa: E402
from sushicore.tools.checking.checker import Checker, Issue, run  # noqa: E402

#: The questions a language answers, in the order each pack gives them.
K_SLOTS = (
    "Layout",
    "Style",
    "Comments",
    "Public surface",
    "Version source",
    "Paths and exports",
    "Testing",
    "Logging",
)
#: Packs about a technology, which any language may use.
K_NO_LANGUAGE = frozenset({"gpu-development"})


@dataclass(frozen=True, slots=True)
class Pack:
    """Holds the slots page of one language pack and its second-level headings."""

    page: Path
    sections: tuple[Section, ...]


def rule_slots(pack: Pack) -> Iterator[Issue]:
    """Yields an issue unless the headings are the eight slots, in order."""
    titles = tuple(section.title for section in pack.sections)
    if titles != K_SLOTS:
        yield Issue(pack.page, 1, f"the headings are {', '.join(K_SLOTS)}, in order; found {', '.join(titles)}")


def rule_answered(pack: Pack) -> Iterator[Issue]:
    """Yields an issue for a slot with no text under it."""
    for section in pack.sections:
        if not section.has_text:
            fault = f"the slot {section.title} is empty; say what the language has instead"
            yield Issue(pack.page, section.line, fault)


def _read_pack(page: Path) -> Pack:
    """Returns the slots page of a pack, one without headings when the page does not exist."""
    text = page.read_text(encoding="utf-8") if page.is_file() else ""
    return Pack(page, tuple(section for section in sections_of(text) if section.level == 2))


def collect(paths: list[Path]) -> Iterable[Pack]:
    """Returns each language pack the registry of a checkout names."""
    return [
        _read_pack(root / "skills" / name / "references" / "slots.md")
        for root in paths
        for name, layer in read_registry(root).layers.items()
        if layer == "pack" and name not in K_NO_LANGUAGE
    ]


K_CHECKER = Checker(
    description="Checks that each language pack fills the eight slots.",
    collect=collect,
    rules={"rule_slots": rule_slots, "rule_answered": rule_answered},
)

if __name__ == "__main__":
    sys.exit(run(K_CHECKER))
