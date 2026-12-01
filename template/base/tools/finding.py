# finding.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Formats one finding the way every checker prints it."""

from __future__ import annotations


def format_finding(path: str, line: int, rule: str, message: str) -> str:
    """Returns `path:line: rule: message`."""
    return f"{path}:{line}: {rule}: {message}"
