# check_module_install.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that a repository which is a module carries the install elements."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

from tools.finding import format_finding
from tools.settings import read_table
from tools.text_files import read_lines

K_README = "README.md"
K_STANDALONE = "Standalone"
#: The files a module names in `[module]`: its manifest and its dependency declaration.
K_ELEMENT_FILES = ("manifest", "declaration")


def rule_element_files(root: Path, module: Mapping[str, Any]) -> Iterator[str]:
    """Yields a finding for each install element file that is unset or missing."""
    for element in K_ELEMENT_FILES:
        name = str(module.get(element, ""))
        if not name:
            message = f"[module] sets no {element}"
            yield format_finding("tools/steps.toml", 1, "rule_element_files", message)
        elif not (root / name).is_file():
            message = f"the module's {element} is missing"
            yield format_finding(name, 1, "rule_element_files", message)


def rule_install_headings(root: Path, module: Mapping[str, Any]) -> Iterator[str]:
    """Yields a finding for each of the two install headings the README lacks."""
    path = root / K_README
    headings = []
    if path.is_file():
        headings = [
            line.lstrip("#").strip() for line in read_lines(path) if line.startswith("#")
        ]
    tool = str(module.get("workspace_tool", ""))
    for wanted in (K_STANDALONE, f"With {tool}" if tool else "With "):
        if not any(heading.startswith(wanted) for heading in headings):
            message = f"needs the heading {wanted}"
            yield format_finding(K_README, 1, "rule_install_headings", message)


K_RULES: tuple[Callable[[Path, Mapping[str, Any]], Iterator[str]], ...] = (
    rule_element_files,
    rule_install_headings,
)


def check_module_install(root: Path) -> list[str]:
    """Returns the findings over a module, and none when `[module]` is not set."""
    module = read_table(root, "module")
    if not module:
        return []
    return [finding for rule in K_RULES for finding in rule(root, module)]
