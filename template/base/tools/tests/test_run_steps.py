# test_run_steps.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the step runner and the test command over it (conformance row C15)."""

from __future__ import annotations

import contextlib
import io
import tempfile

import unittest
from pathlib import Path

from tools.run_steps import Step, main, run_steps


def step(code: int, requires: str) -> Step:
    """Returns a step that exits with ``code``."""
    command = ("python", "-c", f"raise SystemExit({code})")
    return Step("s", command, (requires,), False)


K_TEST_SIZE = "medium"


class RunStepsTest(unittest.TestCase):
    """Tests run_steps."""

    def setUp(self) -> None:
        """Creates an empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_failing_step_is_named(self) -> None:
        """Returns the name of the failure."""
        with contextlib.redirect_stdout(io.StringIO()):
            failed = run_steps(self.root, [step(1, ".")])

        self.assertEqual(["s"], failed)

    def test_test_command_runs_only_the_test_steps(self) -> None:
        """Passes while a failing step that is no test stays unrun."""
        (self.root / "tools").mkdir()
        steps = (
            '[[step]]\nname = "lint"\ncommand = ["python", "-c", "raise SystemExit(1)"]\n'
            'requires = "."\n[[step]]\nname = "unit"\ncommand = ["python", "-c", "pass"]\n'
            'requires = "."\ntest = true\n'
        )
        (self.root / "tools" / "steps.toml").write_text(steps, encoding="utf-8")

        self.assertEqual(0, main(self.root, []))

    def test_step_without_its_required_path_is_skipped(self) -> None:
        """Does not run the command."""
        with contextlib.redirect_stdout(io.StringIO()):
            failed = run_steps(self.root, [step(1, "absent.toml")])

        self.assertEqual([], failed)
