# git_runner.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs one git command in a repository and returns what it prints."""

from __future__ import annotations

import subprocess
from pathlib import Path

K_TIMEOUT_S = 60


def git(root: Path, *arguments: str, stdin: str | None = None) -> str | None:
    """Returns what a git command prints, or None when git is missing or refuses it."""
    try:
        done = subprocess.run(
            ["git", *arguments],
            cwd=root,
            input=None if stdin is None else stdin.encode("utf-8"),
            capture_output=True,
            check=False,
            timeout=K_TIMEOUT_S,
        )
    except FileNotFoundError:
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def git_paths(root: Path, *arguments: str) -> list[str]:
    """Returns the paths a git command lists with `-z`, none when it fails."""
    return [key for key in (git(root, *arguments, "-z") or "").split("\0") if key]
