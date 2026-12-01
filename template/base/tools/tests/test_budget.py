# test_budget.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the budget reader (conformance row C16)."""

from __future__ import annotations

import unittest

from tools.budget import Exemption, Run, judge, parse_exemptions
from tools.junit import CaseTime

K_TEST_SIZE = "small"


def rules(cases: tuple[CaseTime, ...], exemptions: tuple[Exemption, ...] = ()) -> list[str]:
    """Returns the rule names a run of the cases breaks, with B-1 open."""
    run = Run("run.xml", cases, exemptions, frozenset({"B-1"}))
    return [finding.split(": ")[1] for finding in judge(run)]


class BudgetTest(unittest.TestCase):
    """Tests judge and parse_exemptions."""

    def test_cases_under_their_budgets_pass(self) -> None:
        """Accepts a small case under 100 ms and a medium one under 5 s."""
        self.assertEqual([], rules((CaseTime("a", "small", 0.09), CaseTime("b", "medium", 4.9))))

    def test_case_over_its_budget_or_timeout_fails(self) -> None:
        """Fails a small case over 100 ms, and one past the 1 s timeout on both counts."""
        self.assertEqual(["rule_budget"], rules((CaseTime("a", "small", 0.2),)))
        self.assertEqual(["rule_timeout", "rule_budget"], rules((CaseTime("a", "small", 1.5),)))

    def test_exempted_case_passes_until_it_falls_under_half_its_budget(self) -> None:
        """Passes an exempted slow case and fails the exemption once the case takes 40 ms."""
        exempt = (Exemption("a", "B-1"),)

        self.assertEqual([], rules((CaseTime("a", "small", 0.3),), exempt))
        self.assertEqual(["rule_exemption_earned"], rules((CaseTime("a", "small", 0.04),), exempt))

    def test_exemption_on_a_closed_entry_and_an_unsized_case_fail(self) -> None:
        """Fails an exemption whose entry is not open and a case of no size."""
        self.assertEqual(["rule_exemption_open"], rules((), (Exemption("a", "B-9"),)))
        self.assertEqual(["rule_sized"], rules((CaseTime("a", "", 0.01),)))

    def test_pre_merge_run_over_ten_minutes_fails(self) -> None:
        """Fails 130 medium cases of 4.9 s, 637 s in all."""
        cases = tuple(CaseTime(f"c{n}", "medium", 4.9) for n in range(130))

        self.assertEqual(["rule_pre_merge"], rules(cases))

    def test_exemptions_file_reads_test_and_entry(self) -> None:
        """Reads one exemption per table."""
        text = '[[exemption]]\ntest = "pkg.T.test_a"\nbacklog = "B-1"\n'

        self.assertEqual((Exemption("pkg.T.test_a", "B-1"),), parse_exemptions(text))
