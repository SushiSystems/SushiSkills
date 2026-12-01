# test_entry.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading one backlog entry from its cells."""

from __future__ import annotations

import datetime
import unittest

from tools.backlog.entry import BacklogError, entry_from_cells

K_TEST_SIZE = "small"
K_CELLS = ("B-4", "P2", "open", "Fix x", "x passes", "", "`a.py`", "", "2026-11-01")


class EntryTest(unittest.TestCase):
    """Tests entry_from_cells and the age of an entry."""

    def test_well_formed_cells_read_as_an_entry(self) -> None:
        """Reads the number, the priority and the date."""
        entry = entry_from_cells(K_CELLS)

        read = (entry.ident, entry.priority, entry.opened)
        self.assertEqual(("B-4", "P2", datetime.date(2026, 11, 1)), read)

    def test_each_refused_value_raises(self) -> None:
        """Refuses a short row, a bad ID, priority, state and date."""
        rows = (
            K_CELLS[:8],
            ("X-4", *K_CELLS[1:]),
            ("B-4", "P9", *K_CELLS[2:]),
            ("B-4", "P2", "done", *K_CELLS[3:]),
            (*K_CELLS[:8], "2026-13-01"),
        )
        for row in rows:
            with self.subTest(row=row), self.assertRaises(BacklogError):
                entry_from_cells(row)

    def test_p2_entry_is_late_after_ninety_days(self) -> None:
        """Holds a P2 entry to 90 days."""
        entry = entry_from_cells(K_CELLS)

        self.assertEqual(
            (False, True),
            (entry.is_late(datetime.date(2027, 1, 30)), entry.is_late(datetime.date(2027, 1, 31))),
        )
