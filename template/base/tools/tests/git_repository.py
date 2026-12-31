# git_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives a test a git repository of its own in a temporary folder."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

K_IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.com")


class GitRepositoryCase(unittest.TestCase):
    """Holds one empty repository per test."""

    def setUp(self) -> None:
        """Creates the repository on `main`."""
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q", "-b", "main")

    def git(self, *arguments: str) -> str:
        """Runs a git command that has to succeed and returns what it prints."""
        done = subprocess.run(
            ["git", *K_IDENTITY, "-c", "core.autocrlf=false", *arguments],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=True,
            timeout=8,
        )
        return done.stdout.strip()

    def write(self, key: str, text: str) -> None:
        """Writes a file of the repository and stages it."""
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        self.git("add", key)

    def commit(self, key: str, text: str) -> None:
        """Commits one file, dated far enough back that no new commit shares its time."""
        self.write(key, text)
        self.git("commit", "-q", "-m", f"add {key}", "--date=2026-01-01T00:00:00Z")
