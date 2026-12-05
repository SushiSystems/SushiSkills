# skill_map.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Builds the skill map of the AGENTS.md block from the doctrine's map and the layer's pairs."""

from __future__ import annotations

import re
from pathlib import Path

K_UPSTREAM = Path(__file__).resolve().parents[2]
K_DOCTRINE_MAP = K_UPSTREAM / "skills" / "sushiskills" / "references" / "skill-map.md"
K_LAYER_SKILL = K_UPSTREAM / "sushisystems" / "sushisystems-specific" / "SKILL.md"
K_MAP_PLACEHOLDER = "<skill-map>"
K_TABLE_ROW = re.compile(r"^\| (?P<task>.+?) \| (?P<skill>.+?) \|(?: (?P<extra>.+?) \|)?$", re.MULTILINE)
K_NAMED = re.compile(r"`([a-z0-9-]+)`")


def _table_rows(text: str) -> list[tuple[str, str]]:
    """Returns the first two cells of each body row of every markdown table in the text."""
    rows = []
    for match in K_TABLE_ROW.finditer(text):
        task, skill = match["task"], match["skill"]
        if set(task) <= {"-", " "} or not K_NAMED.search(skill + task):
            continue
        rows.append((task, skill))
    return rows


def layer_pairs() -> dict[str, list[str]]:
    """Returns, for each doctrine skill, the Sushi skills ``sushisystems-specific`` loads beside it."""
    pairs: dict[str, list[str]] = {}
    for doctrine, sushi in _table_rows(K_LAYER_SKILL.read_text(encoding="utf-8")):
        for name in K_NAMED.findall(doctrine):
            pairs.setdefault(name, []).extend(K_NAMED.findall(sushi))
    return pairs


def skill_map() -> str:
    """Returns the doctrine's skill map as one table whose rows also name each paired Sushi skill."""
    pairs = layer_pairs()
    lines = ["| Task touches | Load |", "| --- | --- |"]
    for task, skill in _table_rows(K_DOCTRINE_MAP.read_text(encoding="utf-8")):
        names = K_NAMED.findall(skill)
        names += [paired for name in names for paired in pairs.get(name, [])]
        lines.append(f"| {task} | {', '.join(f'`{name}`' for name in names)} |")
    return "\n".join(lines)
