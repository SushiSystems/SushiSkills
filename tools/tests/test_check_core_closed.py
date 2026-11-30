# test_check_core_closed.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the rules of tools/skills/check_core_closed.py on lines held in memory."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills"))

import check_core_closed as closed  # noqa: E402

K_TEST_SIZE = "medium"


def line(text: str) -> closed.Line:
    """Returns a line of a repository holding the testing skill and one script."""
    return closed.Line(
        "skills/testing/SKILL.md",
        1,
        text,
        frozenset({"testing"}),
        frozenset({"testing", "performance"}),
        frozenset({"check_repository.py"}),
    )


class ClosureRuleTest(unittest.TestCase):
    """Covers each rule with a finding and a clean line."""

    def test_company_term_is_reported(self) -> None:
        """Reports the command placeholder."""
        self.assertEqual(1, len(list(closed.rule_company_term(line("run `<cli> check`")))))

    def test_only_the_missing_script_is_reported(self) -> None:
        """Distinguishes a present script from an absent one."""
        text = "`check_docs.py` and `check_repository.py`"

        found = list(closed.rule_missing_script(line(text)))

        self.assertEqual(["script check_docs.py is not in the new repository"], found)

    def test_only_the_uncopied_skill_is_reported(self) -> None:
        """Distinguishes a copied skill from an uncopied one."""
        found = list(closed.rule_missing_skill(line("see `performance` and `testing`")))

        self.assertEqual(["skill performance is not copied"], found)

    def test_core_is_closed(self) -> None:
        """Runs every rule over what init copies today."""
        self.assertEqual([], closed.check(closed.init_repository.K_SOURCE))
