# test_check_command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the check command (conformance row C1)."""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.check_command import main

K_TEST_SIZE = "medium"
K_STEP = '[[step]]\nname = "unit"\ncommand = ["python", "-c", "print(\'noise\')"]\nrequires = "."\n'


class CheckCommandTest(unittest.TestCase):
    """Runs the check on a temporary repository with one passing step."""

    def check(self, changelog: str) -> tuple[int, str]:
        """Writes the repository with a changelog and returns the exit code and the output."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tools").mkdir()
            (root / "tools" / "steps.toml").write_text("exclude = []\n" + K_STEP, encoding="utf-8")
            (root / "docs" / "reference").mkdir(parents=True)
            (root / "docs" / "reference" / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(root, [])
        return code, out.getvalue()

    def test_finding_is_printed_and_fails_the_run(self) -> None:
        """Prints the changelog finding and the failed part, and exits 1."""
        code, out = self.check("# Changelog\n\n## v1.0.0\n")

        self.assertEqual(1, code)
        self.assertIn("docs/reference/CHANGELOG.md:1: rule_changelog:", out)
        self.assertNotIn("noise", out)
