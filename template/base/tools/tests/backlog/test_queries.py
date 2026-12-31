# test_queries.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the read questions of the backlog (conformance row C3)."""

from __future__ import annotations

import datetime
import unittest

from tools.backlog.entry import Entry
from tools.backlog.queries import (
    EntryFilter,
    entries_on,
    filter_entries,
    next_entries,
    source_path,
)

K_TEST_SIZE = "small"
K_TODAY = datetime.date(2026, 12, 1)


def entry(number: int, priority: str, state: str, opened: str, source: str = "") -> Entry:
    """Returns an entry with the given fields and filler text."""
    blocked = "B-1" if state == "blocked" else ""
    return Entry(
        number, priority, state, "t", "d", blocked, source, "", datetime.date.fromisoformat(opened)
    )


K_ENTRIES = (
    entry(1, "P2", "open", "2026-11-01", "`source/a/`"),
    entry(2, "P1", "open", "2026-11-20", "`source/a/b.py` §2"),
    entry(3, "P1", "open", "2026-11-18"),
    entry(4, "P0", "blocked", "2026-11-01"),
    entry(5, "P0", "decision", "2026-11-01"),
)


class QueriesTest(unittest.TestCase):
    """Tests next_entries, filter_entries and entries_on."""

    def test_next_takes_ready_entries_by_priority_then_age(self) -> None:
        """Skips blocked and decision entries; the older of two P1 entries comes first."""
        found = [e.ident for e in next_entries(K_ENTRIES, 5)]

        self.assertEqual(["B-3", "B-2", "B-1"], found)

    def test_list_filters_by_priority_range_and_lateness(self) -> None:
        """Keeps P0 and P1 entries, and of those the ones past their limit."""
        found = filter_entries(K_ENTRIES, EntryFilter(priorities="P0..P1", late_only=True), K_TODAY)

        self.assertEqual(["B-4", "B-5"], [e.ident for e in found])

    def test_here_finds_entries_on_a_file_and_on_its_folder(self) -> None:
        """Matches a Source file and a Source folder holding the path."""
        found = entries_on(K_ENTRIES, "source/a/b.py")

        self.assertEqual(["B-1", "B-2"], [e.ident for e in found])

    def test_source_is_read_whole_and_as_git_writes_it(self) -> None:
        """Keeps a space, drops a section and turns a Windows path around."""
        cases = {
            "docs/a b.md": "docs/a b.md",
            "`docs/a b.md` §2": "docs/a b.md",
            ".\\source\\a\\": "source/a",
            "": "",
        }

        self.assertEqual(cases, {source: source_path(source) for source in cases})
