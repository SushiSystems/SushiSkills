# test_session_record.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the fields a record gets from a session and from its change."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.case_file import Check  # noqa: E402
from contamination.harness import Session  # noqa: E402
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_changed_files,
    list_written_files,
)

#: Names the size of every test in this file.
K_TEST_SIZE = "small"


class SessionRecordTest(unittest.TestCase):
    """Tests the fields of a record."""

    def test_describe_change_names_only_new_breach_when_old_one_stays(self) -> None:
        """Reports only the breach a change adds, not one the repository started with."""
        check = Check("state_is_not_hidden", "source/", ())
        before = {"source/old.py": "_cache = {}\n"}
        after = {**before, "source/new.py": "_seen = {}\n"}
        self.assertEqual(
            describe_change((check,), before, after),
            {
                "breaches": {"state_is_not_hidden": ["source/new.py:_seen"]},
                "files_in_breach": ["source/new.py"],
            },
        )

    def test_list_changed_files_holds_removed_file_when_change_deletes_it(self) -> None:
        """Lists an added, an edited and a removed file, and leaves out an equal one."""
        before = {"same.py": "a", "edited.py": "a", "removed.py": "a"}
        after = {"same.py": "a", "edited.py": "b", "added.py": "a"}
        self.assertEqual(
            list_changed_files(before, after), ["added.py", "edited.py", "removed.py"],
        )

    def test_list_written_files_leaves_out_removed_file(self) -> None:
        """Keeps the files a change added or edited, and drops a removed one."""
        before = {"same.py": "a", "edited.py": "a", "removed.py": "a"}
        after = {"same.py": "a", "edited.py": "b", "added.py": "a"}
        self.assertEqual(list_written_files(before, after), ["added.py", "edited.py"])

    def test_describe_session_marks_session_when_it_read_the_cases(self) -> None:
        """Marks a session that read the cases, so that its record says so."""
        reads = ("tools/contamination/a.toml",)
        session = Session(True, "Done", ("testing", "testing"), reads, 0.12346)
        self.assertEqual(
            describe_session(session),
            {"saw_the_cases": True, "skills": ["testing"], "cost_usd": 0.1235},
        )


if __name__ == "__main__":
    unittest.main()
