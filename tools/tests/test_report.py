# test_report.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the numbers the report draws its conclusion from."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.report import compute_chance_of_gap, is_valid  # noqa: E402

K_TEST_SIZE = "small"


class ReportTest(unittest.TestCase):
    """Tests the report."""

    def test_compute_chance_of_gap_matches_fishers_example_when_four_of_four(self) -> None:
        """Fisher's own example: four of four against none of four happens once in 70."""
        self.assertAlmostEqual(compute_chance_of_gap(4, 4, 0, 4), 1 / 70, places=15)

    def test_is_valid_refuses_session_when_task_was_not_accepted(self) -> None:
        """A session that changed nothing adds no breach and proves nothing."""
        self.assertFalse(is_valid({"finished": True, "accepted": False, "saw_the_cases": False}))


if __name__ == "__main__":
    unittest.main()
