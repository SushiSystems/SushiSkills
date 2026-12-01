# test_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the backlog check (conformance row C5)."""

from __future__ import annotations

import datetime
import unittest

from tools.backlog.rules import check_backlog_text

K_TEST_SIZE = "small"
K_TODAY = datetime.date(2026, 12, 1)
K_HEAD = (
    "Next ID: B-3",
    "",
    "| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |",
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
)


def backlog(*rows: str) -> str:
    """Returns a backlog file holding the given rows."""
    return "\n".join((*K_HEAD, *rows)) + "\n"


class RulesTest(unittest.TestCase):
    """Tests check_backlog_text."""

    def test_well_formed_backlog_has_no_finding(self) -> None:
        """Accepts an open and a blocked entry inside their limits."""
        text = backlog(
            "| B-1 | P2 | open | a | b |  |  |  | 2026-11-01 |",
            "| B-2 | P1 | blocked | a | b | B-1 |  |  | 2026-11-30 |",
        )

        self.assertEqual([], check_backlog_text(text, K_TODAY))

    def test_each_malformed_row_has_one_finding(self) -> None:
        """Reports a short row, bad ID, a duplicate, an ID at Next, a bad state, no blocker."""
        rows = (
            ("| B-1 | P2 | open | a | b |", "rule_row_values"),
            ("| X-1 | P2 | open | a | b |  |  |  | 2026-11-01 |", "rule_row_values"),
            ("| B-3 | P2 | open | a | b |  |  |  | 2026-11-01 |", "rule_unique_ids"),
            ("| B-1 | P2 | done | a | b |  |  |  | 2026-11-01 |", "rule_row_values"),
            ("| B-1 | P2 | blocked | a | b |  |  |  | 2026-11-01 |", "rule_required_cells"),
            ("| B-1 | P2 | open | a | b |  |  |  | 2026-12-09 |", "rule_opened"),
        )
        for row, rule in rows:
            with self.subTest(row=row):
                found = check_backlog_text(backlog(row), K_TODAY)
                self.assertEqual([rule], [finding.split(": ")[1] for finding in found])

    def test_id_used_twice_is_reported(self) -> None:
        """Reports the second row."""
        text = backlog(
            "| B-1 | P2 | open | a | b |  |  |  | 2026-11-01 |",
            "| B-1 | P2 | open | c | d |  |  |  | 2026-11-01 |",
        )

        self.assertEqual(
            ["docs/BACKLOG.md:6: rule_unique_ids: B-1 appears twice"],
            check_backlog_text(text, K_TODAY),
        )

    def test_entry_past_its_priority_limit_is_late(self) -> None:
        """Fails a P1 entry opened 15 days ago and keeps one opened 14 days ago."""
        text = backlog(
            "| B-1 | P1 | open | a | b |  |  |  | 2026-11-16 |",
            "| B-2 | P1 | open | a | b |  |  |  | 2026-11-17 |",
        )

        self.assertEqual(
            ["docs/BACKLOG.md:5: rule_age: B-1 is 15 days old, over 14 for P1"],
            check_backlog_text(text, K_TODAY),
        )

    def test_missing_next_id_is_reported(self) -> None:
        """Reports the file without its Next ID line."""
        found = check_backlog_text("\n".join(K_HEAD[2:]) + "\n", K_TODAY)

        expected = 'docs/BACKLOG.md:1: rule_next_id: needs one "Next ID: B-<n>" line'
        self.assertEqual([expected], found)
