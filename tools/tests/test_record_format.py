# test_record_format.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that a record of the first format is read for what it said and no more."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.record_format import RecordUnreadableError, read_records  # noqa: E402

K_TEST_SIZE = "medium"


class RecordFormatTest(unittest.TestCase):
    """Reads files of one record."""

    def read(self, record: dict[str, object]) -> dict[str, object]:
        """Returns a record as the reader gives it back."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "2026_12_27.jsonl"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            return read_records([path])[0]

    def test_record_of_format_one_belongs_to_the_run_of_its_file(self) -> None:
        """Two days with different texts were both called "skills"; their files keep them apart."""
        record = self.read({"format_version": 1, "case": "a", "arm": "skills", "harness": "h"})
        self.assertEqual(("2026_12_27", True, ""), (record["run"], record["baseline"], record["skills_commit"]))

    def test_review_of_format_one_is_no_session_of_its_author(self) -> None:
        """It named the author's harness beside the reviewer's model."""
        review = {
            "format_version": 1, "case": "a", "arm": "review", "harness": "h", "breaches_before_review": {},
        }
        record = self.read(review)
        self.assertEqual("unrecorded", record["harness"])
        self.assertIn("h, model", record["author"])

    def test_reader_refuses_a_newer_format_and_a_step_of_a_chain(self) -> None:
        """Neither can be counted as a session on a case."""
        for record in ({"format_version": 3, "case": "a"}, {"format_version": 2, "chain": "a"}):
            with self.subTest(record=record), self.assertRaises(RecordUnreadableError):
                self.read(record)


if __name__ == "__main__":
    unittest.main()
