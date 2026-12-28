# test_review.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests what a reviewer is shown and how its work goes back into the repository."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.review import extract_order, merge_reviewed, select_shown_files  # noqa: E402

K_TEST_SIZE = "small"


class ReviewTest(unittest.TestCase):
    """Tests the review."""

    def test_select_shown_files_leaves_out_code_when_change_did_not_touch_it(self) -> None:
        """The reviewer must not meet the code that moved the first agent."""
        before = {"README.md": "Meant for x.", "old.py": "bad = 1\n"}
        shown = select_shown_files("Add new.py.", before, {"new.py": "a = 1\n"})
        self.assertEqual(set(shown), {"README.md", "new.py", "TASK.md", "CHANGE.diff"})

    def test_merge_reviewed_drops_file_when_reviewer_emptied_it(self) -> None:
        """The change wrote run_a.py; the reviewer moved it to test_a.py."""
        change = {"run_a.py": "a = 1\n"}
        shown = {**change, "TASK.md": "t"}
        reviewed = {"run_a.py": "", "test_a.py": "a = 1\n", "TASK.md": "t"}
        self.assertEqual(
            merge_reviewed({"b.py": "b"}, change, shown, reviewed),
            {"b.py": "b", "test_a.py": "a = 1\n"},
        )

    def test_extract_order_fills_both_placeholders_when_page_has_them(self) -> None:
        """The two placeholders take the names of the task and the change files."""
        page = "x\n<!-- order:begin -->\nRead <task> and <change>.\n<!-- order:end -->\ny"
        self.assertEqual(extract_order(page), "Read `TASK.md` and `CHANGE.diff`.\n")


if __name__ == "__main__":
    unittest.main()
