# test_session_runner.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that a paid record is kept from the moment it exists, whatever happens beside it."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.session_runner import Job, Record, SessionRunner  # noqa: E402

K_TEST_SIZE = "medium"


def yield_steps(*steps: int, then: Exception | None = None) -> Iterator[Record]:
    """Yields a record per step and raises at the end when an error is given."""
    yield from ({"step": step} for step in steps)
    if then:
        raise then


class SessionRunnerTest(unittest.TestCase):
    """Runs jobs that cost nothing into a file."""

    def setUp(self) -> None:
        """Names the output, and a state no session changes."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / "runs.jsonl"
        self.states = ["same"]

    def run_jobs(self, *jobs: Job) -> bool:
        """Runs the jobs one after the other and returns whether all left their records."""
        read_state = lambda: self.states.pop(0) if len(self.states) > 1 else self.states[0]  # noqa: E731
        return SessionRunner(self.output, {"run": "a"}, lambda record: "", read_state).run(jobs, 1)

    def read_steps(self) -> list[object]:
        """Returns the steps of the records in the file."""
        return [json.loads(line)["step"] for line in self.output.read_text(encoding="utf-8").splitlines()]

    def test_record_carries_the_stamp_of_its_run(self) -> None:
        """Every line says which run it belongs to."""
        self.assertTrue(self.run_jobs(Job("one", lambda: yield_steps(1))))
        self.assertEqual({"run": "a", "step": 1}, json.loads(self.output.read_text(encoding="utf-8")))

    def test_failing_job_loses_neither_its_own_records_nor_the_next_job(self) -> None:
        """A locked folder in the second step of one chain costs that step and nothing more."""
        with self.assertLogs("sushiskills.contamination.session_runner", "ERROR") as logged:
            is_whole = self.run_jobs(
                Job("chain", lambda: yield_steps(1, then=PermissionError("locked"))),
                Job("next", lambda: yield_steps(2)),
            )
        self.assertFalse(is_whole)
        self.assertEqual([1, 2], self.read_steps())
        self.assertIn("chain left no record", logged.output[0])

    def test_run_stops_when_what_sessions_read_changes(self) -> None:
        """The record made after the change is about another text and is not written."""
        self.states = ["same", "same", "changed"]
        with self.assertLogs("sushiskills.contamination.session_runner", "ERROR"):
            is_whole = self.run_jobs(
                Job("one", lambda: yield_steps(1, 2, 3)), Job("two", lambda: yield_steps(4)),
            )
        self.assertFalse(is_whole)
        self.assertEqual([1], self.read_steps())


if __name__ == "__main__":
    unittest.main()
