# settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the project's settings, which live in tools/steps.toml."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from tools.text_files import read_text

K_SETTINGS = "tools/steps.toml"


def read_settings(root: Path) -> dict[str, Any]:
    """Returns the whole settings file, or an empty table when the repository has none."""
    path = root / K_SETTINGS
    if not path.is_file():
        return {}
    return tomllib.loads(read_text(path))


def read_table(root: Path, name: str) -> dict[str, Any]:
    """Returns one table of the settings, empty when the file does not set it."""
    value = read_settings(root).get(name, {})
    return value if isinstance(value, dict) else {}


def read_list(root: Path, name: str) -> list[Any]:
    """Returns one array of the settings, empty when the file does not set it."""
    value = read_settings(root).get(name, [])
    return value if isinstance(value, list) else []
