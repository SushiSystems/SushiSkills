# python_source.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Parses Python source for the checks that read it by syntax."""

from __future__ import annotations

import ast


def parse_python(text: str) -> ast.Module | None:
    """Returns the syntax tree of a file, or None for one that does not parse.

    `check_text_files` reports the file that does not parse.
    """
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None
