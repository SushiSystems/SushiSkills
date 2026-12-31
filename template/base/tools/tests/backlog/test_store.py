# test_store.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading and rendering the backlog file."""

from __future__ import annotations

import dataclasses
import unittest

from tools.backlog.store import parse_backlog, render_backlog

K_TEST_SIZE = "small"
K_TEXT = "\n".join(
    (
        "# Backlog",
        "",
        "Next ID: B-3",
        "",
        "| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        "| B-2 | P1 | open | Fix y | y passes |  |  |  | 2026-11-02 |",
        "| B-1 | P2 | open | Fix x | x passes |  | `a.py` |  | 2026-11-01 |",
        "",
        "Text after the table.",
    )
) + "\n"


class StoreTest(unittest.TestCase):
    """Tests parse_backlog and render_backlog."""

    def test_file_reads_as_entries_and_next_number(self) -> None:
        """Reads both rows and the Next ID."""
        backlog = parse_backlog(K_TEXT).backlog()

        read = ([e.ident for e in backlog.entries], backlog.next_number)
        self.assertEqual((["B-2", "B-1"], 3), read)

    def test_blank_line_does_not_end_the_table(self) -> None:
        """Reads the row after it, and names a row that other text cuts off."""
        row = "| B-1 | P2 | open | Fix x |"
        parted = parse_backlog(K_TEXT.replace(row, "\n" + row))
        cut = parse_backlog(K_TEXT.replace(row, "Text.\n" + row))

        self.assertEqual((2, ()), (len(parted.rows), parted.stray_lines))
        self.assertEqual((1, (9,)), (len(cut.rows), cut.stray_lines))

    def test_rendering_keeps_the_text_and_orders_rows_by_number(self) -> None:
        """Rewrites the Next ID and the rows, nothing else."""
        layout = parse_backlog(K_TEXT)
        backlog = dataclasses.replace(layout.backlog(), next_number=4)

        text = render_backlog(layout, backlog)

        expected = K_TEXT.replace("Next ID: B-3", "Next ID: B-4").replace(
            "| B-2 | P1 | open | Fix y | y passes |  |  |  | 2026-11-02 |\n"
            "| B-1 | P2 | open | Fix x | x passes |  | `a.py` |  | 2026-11-01 |",
            "| B-1 | P2 | open | Fix x | x passes |  | `a.py` |  | 2026-11-01 |\n"
            "| B-2 | P1 | open | Fix y | y passes |  |  |  | 2026-11-02 |",
        )
        self.assertEqual(expected, text)
