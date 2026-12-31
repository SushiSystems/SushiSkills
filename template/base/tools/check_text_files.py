# check_text_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each file the other checks read is UTF-8 text, and each Python file parses."""

from __future__ import annotations

import ast
from collections.abc import Callable, Iterator
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import list_files
from tools.text_files import read_text

K_SUFFIXES = (
    ".md",
    ".toml",
    ".yml",
    ".yaml",
    ".py",
    ".rs",
    ".ts",
    ".tsx",
    ".hpp",
    ".h",
    ".cpp",
    ".cc",
    ".glsl",
)


def rule_utf8(root: Path, key: str) -> Iterator[str]:
    """Yields a finding for a file that holds a byte no UTF-8 text has."""
    data = (root / key).read_bytes()
    try:
        data.decode("utf-8")
    except UnicodeDecodeError as error:
        line = data.count(b"\n", 0, error.start) + 1
        message = f"byte {data[error.start]:#04x} is not UTF-8; save the file as UTF-8"
        yield format_finding(key, line, "rule_utf8", message)


def rule_python_syntax(root: Path, key: str) -> Iterator[str]:
    """Yields a finding for a Python file that does not parse, which the other checks pass over."""
    if not key.endswith(".py"):
        return
    try:
        ast.parse(read_text(root / key))
    except SyntaxError as error:
        yield format_finding(key, error.lineno or 1, "rule_python_syntax", str(error.msg))
    except ValueError as error:
        yield format_finding(key, 1, "rule_python_syntax", str(error))


K_RULES: tuple[Callable[[Path, str], Iterator[str]], ...] = (rule_utf8, rule_python_syntax)


def check_text_files(root: Path) -> list[str]:
    """Returns the findings of every rule over each text file."""
    return [
        finding
        for key in list_files(root, K_SUFFIXES)
        for rule in K_RULES
        for finding in rule(root, key)
    ]
