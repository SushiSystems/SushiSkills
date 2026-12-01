# test_pre_commit.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that the pre-commit command checks the staged copy (conformance row C2)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

K_TEST_SIZE = "medium"
K_TOOLS = Path(__file__).resolve().parents[1]
K_BAD_CHANGELOG = "# Changelog\n\n## v1.0.0\n"
K_GOOD_CHANGELOG = "# Changelog\n\n## Unreleased\n"


def clean_environment() -> dict[str, str]:
    """Returns the environment without the GIT_ variables a hook sets, which name another clone."""
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return {**environment, "PYTHONDONTWRITEBYTECODE": "1"}


def run(command: list[str], root: Path) -> subprocess.CompletedProcess[str]:
    """Runs a command in the repository and returns what it printed."""
    return subprocess.run(
        command,
        cwd=root,
        env=clean_environment(),
        capture_output=True,
        text=True,
        timeout=8,
        check=False,
    )


class PreCommitTest(unittest.TestCase):
    """Runs the command in a temporary clone holding these tools and no steps."""

    def setUp(self) -> None:
        """Creates a clone with the tools, an empty steps file and a staged bad changelog."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        ignored = shutil.ignore_patterns("tests", "__pycache__")
        shutil.copytree(K_TOOLS, self.root / "tools", ignore=ignored)
        (self.root / "tools" / "steps.toml").write_text("exclude = []\n", encoding="utf-8")
        changelog = self.root / "docs" / "reference" / "CHANGELOG.md"
        changelog.parent.mkdir(parents=True)
        changelog.write_text(K_BAD_CHANGELOG, encoding="utf-8")
        run(["git", "init", "-q"], self.root)
        run(["git", "add", "-A"], self.root)
        changelog.write_text(K_GOOD_CHANGELOG, encoding="utf-8")

    def test_staged_changelog_is_checked_not_the_working_one(self) -> None:
        """Fails on the staged changelog although the working copy is fixed."""
        done = run([sys.executable, "-m", "tools", "pre-commit"], self.root)

        self.assertEqual(1, done.returncode)
        self.assertIn("docs/reference/CHANGELOG.md:1: rule_changelog", done.stdout)
