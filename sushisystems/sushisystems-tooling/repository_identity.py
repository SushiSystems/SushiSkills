# repository_identity.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads who a repository is: its module name and the alias of its CLI."""

from __future__ import annotations

import re
from pathlib import Path

K_MANIFEST = "sushi-module.toml"
K_ALIAS = re.compile(r'^alias\s*=\s*"([^"]+)"', re.MULTILINE)
K_NAME = re.compile(r'^name\s*=\s*"([^"]+)"', re.MULTILINE)
K_CLI_PROJECT = Path("cli") / "pyproject.toml"
K_SCRIPTS = re.compile(r"^\[project\.scripts\]\n(?P<body>(?:[^\[\n].*\n?)*)", re.MULTILINE)
K_SCRIPT_NAME = re.compile(r"^([A-Za-z0-9_-]+)\s*=", re.MULTILINE)


def _manifest_value(root: Path, key: re.Pattern[str]) -> str | None:
    """Returns the value *key* finds in the module manifest of a repository, or None."""
    manifest = root / K_MANIFEST
    found = key.search(manifest.read_text(encoding="utf-8")) if manifest.is_file() else None
    return found.group(1) if found else None


def alias_of(root: Path) -> str | None:
    """Returns the CLI alias of a repository, or None when it has no CLI.

    The module manifest names it; a repository without one in its manifest, such as SushiStack,
    takes the shortest script name its ``cli/pyproject.toml`` installs.
    """
    named = _manifest_value(root, K_ALIAS)
    project = root / K_CLI_PROJECT
    if named is not None or not project.is_file():
        return named
    scripts = K_SCRIPTS.search(project.read_text(encoding="utf-8"))
    names = K_SCRIPT_NAME.findall(scripts["body"]) if scripts else []
    return min(names, key=len) if names else None


def module_name_of(root: Path) -> str | None:
    """Returns the module name the manifest of a repository gives, or None without a manifest."""
    return _manifest_value(root, K_NAME)
