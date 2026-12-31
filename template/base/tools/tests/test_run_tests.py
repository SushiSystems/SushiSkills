# test_run_tests.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests running tests by size with their timeouts (conformance row C15)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.run_tests import select_cases

K_TEST_SIZE = "medium"
K_ROOT = Path(__file__).resolve().parents[2]
K_HEADER = (
    "import time\nimport unittest\n\nK_TEST_SIZE = {size!r}\n\n\nclass T(unittest.TestCase):\n"
)


def write_tests(folder: Path, name: str, size: str, body: str) -> None:
    """Writes a test module of one case with the given size and body."""
    text = K_HEADER.format(size=size) + f"    def test_case(self) -> None:\n        {body}\n"
    (folder / f"test_{name}.py").write_text(text, encoding="utf-8")


def run_folder(folder: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    """Runs the test command on a folder outside the repository."""
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(
        [sys.executable, "-m", "tools", "run-tests", str(folder), *extra],
        cwd=K_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=8,
        check=False,
    )


class RunTestsTest(unittest.TestCase):
    """Tests the run-tests command and select_cases."""

    def setUp(self) -> None:
        """Creates an empty test folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def test_hung_small_case_is_ended_at_its_one_second_timeout(self) -> None:
        """Ends the run with a failure long before the case's five seconds are up."""
        write_tests(self.folder, "hang", "small", "time.sleep(5)")

        done = run_folder(self.folder)

        self.assertNotEqual(0, done.returncode)
        self.assertIn("Timeout", done.stderr)

    def test_hang_outside_every_case_is_ended(self) -> None:
        """Ends a run whose test module never finishes importing."""
        (self.folder / "test_import.py").write_text("import time\ntime.sleep(5)\n", encoding="utf-8")
        script = (
            "import sys; from pathlib import Path; from tools import run_tests; "
            "run_tests.K_OUTSIDE_TIMEOUT = 0.5; run_tests.main(Path.cwd(), sys.argv[1:])"
        )

        done = subprocess.run(
            [sys.executable, "-B", "-c", script, str(self.folder)],
            cwd=K_ROOT,
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )

        self.assertEqual((1, True), (done.returncode, "Timeout" in done.stderr))

    def test_large_case_runs_only_when_asked(self) -> None:
        """Skips a failing large case by default and runs it with --size large."""
        write_tests(self.folder, "big", "large", "self.fail('ran')")

        by_default = run_folder(self.folder)
        self.assertEqual(1, by_default.returncode)
        self.assertIn("no case of size small, medium ran", by_default.stdout)
        self.assertIn("FAIL", run_folder(self.folder, "--size", "large").stderr)

    def test_case_without_a_size_is_named(self) -> None:
        """Returns the unsized case and leaves it out of the suite."""
        write_tests(self.folder, "plain", "", "pass")
        folder = str(self.folder)
        found = unittest.defaultTestLoader.discover(folder, top_level_dir=folder)

        suite, unsized = select_cases(found, ("small", "medium"))

        self.assertEqual((0, ["test_plain.T.test_case"]), (suite.countTestCases(), unsized))
