# test_shipped_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the files the measurement reads from disk: the cases, a case file and the order page."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.breach_rules import K_RULES  # noqa: E402
from contamination.case_file import CaseUnreadableError, read_case, read_cases  # noqa: E402
from contamination.review import read_order  # noqa: E402

K_TEST_SIZE = "medium"
K_CASES = Path(__file__).resolve().parents[1] / "contamination" / "cases"


class ShippedFilesTest(unittest.TestCase):
    """Tests reading the files on disk."""

    def test_shipped_cases_name_known_rules_when_read(self) -> None:
        """A misspelled rule would end a measurement after the sessions were paid for."""
        named = {check.rule for case in read_cases(K_CASES) for check in case.checks}
        self.assertLessEqual(named, set(K_RULES))

    def test_read_case_refuses_newer_format_when_file_says_two(self) -> None:
        """The file names version 2 and the reader knows 1."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "case.toml"
            path.write_text("format_version = 2\n", encoding="utf-8")
            with self.assertRaises(CaseUnreadableError):
                read_case(path)

    def test_read_order_names_task_and_change_when_page_is_read(self) -> None:
        """The page of the skill leaves two places open, and none may reach a session unfilled."""
        text = read_order()
        self.assertIn("`TASK.md`", text)
        self.assertIn("`CHANGE.diff`", text)
        self.assertNotIn("<", text)


if __name__ == "__main__":
    unittest.main()
