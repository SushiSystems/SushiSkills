# repository_identity.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads who a repository is: its module name, how its CLI is called and the tooling release it needs."""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from pathlib import Path

K_MANIFEST = "sushi-module.toml"
K_CLI_PROJECT = Path("cli") / "pyproject.toml"
#: The aliases PowerShell gives to commands of its own, so that a CLI of that name does not start there.
K_TAKEN_ALIASES = frozenset({"sl", "sp"})


def _table(path: Path, name: str) -> Mapping[str, object]:
    """Returns a top-level table of a TOML file, empty when the file or the table is absent."""
    if not path.is_file():
        return {}
    found = tomllib.loads(path.read_text(encoding="utf-8")).get(name, {})
    return found if isinstance(found, dict) else {}


def _script_names(root: Path) -> list[str]:
    """Returns the names of the scripts a repository's CLI installs, the shortest first."""
    scripts = _table(root / K_CLI_PROJECT, "project").get("scripts", {})
    return sorted(scripts, key=len) if isinstance(scripts, dict) else []


def module_name_of(root: Path) -> str | None:
    """Returns the module name the manifest of a repository gives, or None without a manifest."""
    name = _table(root / K_MANIFEST, "module").get("name")
    return name if isinstance(name, str) else None


def alias_of(root: Path) -> str | None:
    """Returns the CLI alias of a repository, or None when it has no CLI.

    The module manifest names it; a repository without one in its manifest, such as SushiStack,
    takes the shortest script name its ``cli/pyproject.toml`` installs.
    """
    alias = _table(root / K_MANIFEST, "module").get("alias")
    if isinstance(alias, str):
        return alias
    return next(iter(_script_names(root)), None)


def command_of(root: Path, alias: str | None) -> str | None:
    """Returns the name that starts a module's CLI in every shell, or None for a repository that is no module."""
    if alias is None or module_name_of(root) is None:
        return None
    longest = next(reversed(_script_names(root)), alias)
    return longest if alias in K_TAKEN_ALIASES else alias


def tooling_version_of(root: Path, package: str) -> str | None:
    """Returns the lowest release of the tooling package that a repository's CLI requires, or None without one."""
    required = _table(root / K_CLI_PROJECT, "project").get("dependencies", [])
    pin = re.compile(rf"^{re.escape(package)}\s*(?:\[[^\]]*\])?\s*>=\s*([0-9][^\s,;]*)")
    found = [match.group(1) for match in map(pin.match, required if isinstance(required, list) else []) if match]
    return found[0] if found else None
