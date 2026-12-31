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

K_TEST_SIZE = "medium"
K_REPORT = (
    '<testsuite><testcase classname="Small_A" name="Adds" time="{seconds}"/></testsuite>'
)


def step(code: int, requires: str) -> Step:
    """Returns a step that exits with ``code``."""
    command = ("python", "-c", f"raise SystemExit({code})")
    return Step("s", command, (requires,), False)


def reporting_step(text: str) -> Step:
    """Returns a test step that writes a text to its report, or no report for an empty text."""
    write = f"from pathlib import Path; Path('run.xml').write_text({text!r})" if text else "pass"
    return Step("s", ("python", "-c", write), (".",), True, "run.xml")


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

    def test_step_over_its_budget_or_without_its_report_fails(self) -> None:
        """Judges the report the step writes, never one an earlier run left."""
        within, over = (K_REPORT.format(seconds=seconds) for seconds in ("0.01", "0.5"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            found = [run_steps(self.root, [reporting_step(text)]) for text in (within, over, "")]

        self.assertEqual([[], ["s"], ["s"]], found)
        self.assertIn("over the small budget", out.getvalue())
        self.assertIn("s wrote no run.xml", out.getvalue())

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
