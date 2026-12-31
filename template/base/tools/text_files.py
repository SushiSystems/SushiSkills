# text_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the text of a file the checkers judge, whatever its bytes are."""

from __future__ import annotations

from pathlib import Path


def read_text(path: Path) -> str:
    """Returns a file's text without its byte-order mark.

    A byte that is not UTF-8 reads as U+FFFD; `check_text_files` reports the file that holds one.
    """
    return path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")


def read_lines(path: Path) -> tuple[str, ...]:
    """Returns the lines of a file's text."""
    return tuple(read_text(path).splitlines())
