# registry.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads registry.toml, which names the layer of each skill and the one owner of each subject."""

from __future__ import annotations

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

K_REGISTRY = Path("tools/skills/registry.toml")
K_FORMAT_VERSION = 1


@dataclass(frozen=True, slots=True)
class Subject:
    """Holds one subject as the registry states it."""

    name: str
    line: int
    fields: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class Registry:
    """Holds the registry of a checkout: its format, the layer of each skill and the subjects."""

    path: Path
    format_version: object
    layers: Mapping[str, str]
    subjects: tuple[Subject, ...]


def read_registry(root: Path) -> Registry:
    """Returns the registry of a checkout of the skills."""
    path = root / K_REGISTRY
    text = path.read_text(encoding="utf-8")
    data = tomllib.loads(text)
    lines = {line: number for number, line in enumerate(text.splitlines(), start=1)}
    subjects = tuple(
        Subject(name, lines.get(f"[subjects.{name}]", 1), fields)
        for name, fields in data.get("subjects", {}).items()
    )
    return Registry(path, data.get("format_version"), data.get("skills", {}), subjects)
