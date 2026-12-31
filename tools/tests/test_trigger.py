# test_trigger.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that the trigger queries cover the skill map and that their summary counts right."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

K_TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K_TOOLS))

from contamination.trigger import K_QUERIES, read_queries, summarise  # noqa: E402

K_TEST_SIZE = "medium"
K_MAP = K_TOOLS.parent / "skills" / "sushiskills" / "references" / "skill-map.md"
K_MAP_ROW = re.compile(r"\| `([\w-]+)` \|$", re.MULTILINE)


class TriggerTest(unittest.TestCase):
    """Tests the queries and what is said about their sessions."""

    def test_every_skill_of_the_map_is_asked_for_and_no_other(self) -> None:
        """A skill nobody asks for would never show that its description fails."""
        mapped = set(K_MAP_ROW.findall(K_MAP.read_text(encoding="utf-8")))
        asked = {query.loads for query in read_queries(K_QUERIES).queries} - {""}
        self.assertEqual(mapped, asked)

    def test_query_does_not_name_its_skill(self) -> None:
        """A query that holds the name tests nothing about the description."""
        for query in read_queries(K_QUERIES).queries:
            with self.subTest(query=query.text):
                self.assertFalse(query.loads and query.loads in query.text.lower())

    def test_summarise_counts_a_miss_and_what_came_beside_the_wanted_skill(self) -> None:
        """One of two queries is met, and one other skill came in three queries."""
        rows = (("testing", ["testing", "logging"]), ("debugging", []), ("", []))
        records = [
            {"arm": "skills", "skills_commit": "", "query": "q", "loads": loads, "skills": skills}
            for loads, skills in rows
        ]
        lines = summarise(records)
        self.assertIn("1 of 2 queries loaded their skill; 0.33 other skills", lines[0])
        self.assertEqual(["  missed debugging: loaded none: q"], lines[1:])


if __name__ == "__main__":
    unittest.main()
