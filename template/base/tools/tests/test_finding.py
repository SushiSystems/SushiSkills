# test_finding.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the shape of a finding."""

from __future__ import annotations

import unittest

from tools.finding import format_finding

K_TEST_SIZE = "small"


class FindingTest(unittest.TestCase):
    """Tests format_finding."""

    def test_finding_reads_path_line_rule_message(self) -> None:
        """Joins the four parts with colons."""
        self.assertEqual("a.py:3: rule_x: bad", format_finding("a.py", 3, "rule_x", "bad"))
