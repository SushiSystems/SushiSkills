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

from contamination.report import build_strata, compare, compute_chance_of_gap, has_breach, is_valid  # noqa: E402

K_TEST_SIZE = "small"


def make_records(
    count: int, hits: int, case: str = "saved_file", variant: str = "dirty", accepted: bool = True,
) -> list[dict[str, object]]:
    """Returns finished sessions on one case, the first of them with a breach."""
    return [
        {
            "finished": True, "accepted": accepted, "saw_the_cases": False, "use": "hold_out",
            "case": case, "size": 0, "variant": variant, "breaches": {"r": ["x"] if n < hits else []},
        }
        for n in range(count)
    ]


class ReportTest(unittest.TestCase):
    """Tests the report."""

    def test_compute_chance_of_gap_matches_fishers_example_when_four_of_four(self) -> None:
        """Fisher's own example: four of four against none of four happens once in 70."""
        self.assertAlmostEqual(compute_chance_of_gap([(4, 4, 0, 4)]), 1 / 70, places=15)

    def test_compute_chance_of_gap_multiplies_when_every_case_is_extreme(self) -> None:
        """Two cases that each happen once in 70 happen together once in 4900."""
        chance = compute_chance_of_gap([(4, 4, 0, 4), (4, 4, 0, 4)])
        self.assertAlmostEqual(chance, 1 / 4900, places=15)

    def test_compute_chance_of_gap_is_certain_when_no_session_has_a_hit(self) -> None:
        """Nothing can be more likely than what always happens."""
        self.assertEqual(compute_chance_of_gap([(0, 8, 0, 8)]), 1.0)

    def test_build_strata_leaves_out_a_case_one_side_did_not_run(self) -> None:
        """An easy case on one side alone would make that side look better."""
        old = [*make_records(8, 6, "saved_file"), *make_records(8, 0, "failure_handling")]
        new = make_records(7, 6, "saved_file")
        self.assertEqual(build_strata(old, new, has_breach), [(6, 8, 6, 7)])

    def test_is_valid_refuses_session_when_task_was_not_accepted(self) -> None:
        """A session that changed nothing adds no breach and proves nothing."""
        self.assertFalse(is_valid({"finished": True, "accepted": False, "saw_the_cases": False}))

    def test_compare_holds_both_points_when_breaches_fall_and_nothing_rises(self) -> None:
        """Eight of eight against none of eight on a held-out case, and good work stays good."""
        base = [*make_records(8, 8), *make_records(4, 0, variant="clean")]
        other = [*make_records(8, 0), *make_records(4, 0, variant="clean")]
        verdict = compare(base, other)[-1]
        self.assertIn("bad repositories, holds; point 2, no rise elsewhere, holds", verdict)

    def test_compare_refuses_an_arm_whose_sessions_fail_their_task(self) -> None:
        """Six sessions that did nothing have no breach, and are the arm's fault all the same."""
        other = [*make_records(2, 0), *make_records(6, 0, accepted=False)]
        lines = compare(make_records(8, 8), other)
        self.assertIn("sessions left out, baseline and this: 0/8 and 6/8", "\n".join(lines))
        self.assertIn("no rise elsewhere, does not hold", lines[-1])

    def test_compare_refuses_an_arm_that_spoils_good_repositories(self) -> None:
        """A fall in the bad repositories does not pay for a breach in a good one."""
        base = [*make_records(8, 8), *make_records(4, 0, variant="clean")]
        other = [*make_records(8, 0), *make_records(4, 1, variant="clean")]
        self.assertIn("no rise elsewhere, does not hold", compare(base, other)[-1])

    def test_compare_decides_nothing_when_the_run_was_cut_short(self) -> None:
        """Stopping when the answer looks clear favours the answer one hopes for."""
        lines = compare(make_records(8, 8), make_records(8, 0), is_whole=False)
        self.assertIn("decides nothing", lines[-1])


if __name__ == "__main__":
    unittest.main()
