# test_edits.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the write changes of the backlog (conformance row C4)."""

from __future__ import annotations

import datetime
import unittest

from tools.backlog.edits import NewEntry, add_entry, close_entry, set_column
from tools.backlog.entry import BacklogError
from tools.backlog.store import Backlog

K_TEST_SIZE = "small"
K_TODAY = datetime.date(2026, 12, 1)
K_NEW = NewEntry("P2", "Fix the step", "the step test passes", "`source/step.py`")


class EditsTest(unittest.TestCase):
    """Tests add_entry, set_column and close_entry."""

    def test_add_takes_the_next_number_and_moves_it_on(self) -> None:
        """Gives B-7 to the entry and leaves B-8 next, so no ID is reused."""
        backlog, added = add_entry(Backlog((), 7), K_NEW, K_TODAY)

        self.assertEqual(("B-7", "open", 8), (added.ident, added.state, backlog.next_number))

    def test_add_with_a_blocker_is_blocked(self) -> None:
        """Sets the state from Blocked by."""
        _, added = add_entry(Backlog((), 1), NewEntry("P1", "a", "b", blocked_by="B-9"), K_TODAY)

        self.assertEqual("blocked", added.state)

    def test_add_refuses_a_pipe_or_a_long_title(self) -> None:
        """Refuses a value that would break the table or the title limit."""
        for new in (NewEntry("P1", "a | b", "c"), NewEntry("P1", "x" * 91, "c")):
            with self.subTest(new=new), self.assertRaises(BacklogError):
                add_entry(Backlog((), 1), new, K_TODAY)

    def test_set_changes_one_column(self) -> None:
        """Changes the priority and nothing else."""
        backlog, _ = add_entry(Backlog((), 1), K_NEW, K_TODAY)

        changed = set_column(backlog, "B-1", "Pri", "P0").find("B-1")

        self.assertEqual(("P0", "Fix the step"), (changed.priority, changed.title))

    def test_set_refuses_an_unknown_state(self) -> None:
        """Refuses a state outside the four."""
        backlog, _ = add_entry(Backlog((), 1), K_NEW, K_TODAY)

        with self.assertRaises(BacklogError):
            set_column(backlog, "B-1", "State", "done")

    def test_close_deletes_the_entry_and_prints_its_changelog_line(self) -> None:
        """Returns the line naming the date, the scope, the ID, the commit and the source."""
        backlog, _ = add_entry(Backlog((), 1), K_NEW, K_TODAY)

        closed, line = close_entry(backlog, "B-1", K_TODAY, commit="1a2b3c4")

        self.assertEqual((), closed.entries)
        self.assertEqual(
            "- 2026-12-01 — source: Fix the step (B-1, 1a2b3c4, `source/step.py`).", line
        )
