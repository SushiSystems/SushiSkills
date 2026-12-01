# test_known_findings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the known findings list (conformance row C23)."""

from __future__ import annotations

import unittest

from tools.known_findings import Known, apply_known, parse_known

K_TEST_SIZE = "small"
K_FINDING = "docs/a.md:3: rule_links: broken link b.md"
K_KNOWN = (Known("docs/a.md: rule_links: broken link b.md", 1, "B-4"),)
K_OPEN = frozenset({"B-4"})


class KnownFindingsTest(unittest.TestCase):
    """Tests parse_known and apply_known."""

    def test_listed_finding_passes_wherever_its_line_moves(self) -> None:
        """Lets through the finding on another line and keeps an unlisted one."""
        other = "docs/c.md:1: rule_links: broken link d.md"

        left = apply_known([K_FINDING.replace(":3:", ":9:"), other], K_KNOWN, K_OPEN, K_KNOWN)

        self.assertEqual([other], left)

    def test_each_list_entry_out_of_rule_is_reported(self) -> None:
        """Reports an entry gone, one over its count, one on a closed entry, a list grown."""
        cases = (
            ([], K_KNOWN, K_OPEN, K_KNOWN, "no longer found"),
            ([K_FINDING, K_FINDING], K_KNOWN, K_OPEN, K_KNOWN, "over its count"),
            ([K_FINDING], K_KNOWN, frozenset(), K_KNOWN, "is not an open entry"),
            ([K_FINDING], K_KNOWN, K_OPEN, (), "it only shrinks"),
        )
        for findings, known, open_ids, previous, words in cases:
            with self.subTest(words=words):
                left = apply_known(findings, known, open_ids, previous)
                self.assertEqual(1, len(left), left)
                self.assertIn(words, left[0])

    def test_file_reads_its_entries_with_a_default_count(self) -> None:
        """Reads the finding, a count of one and the backlog ID."""
        text = '[[finding]]\nfinding = "docs/a.md: rule_links: broken link b.md"\nbacklog = "B-4"\n'

        self.assertEqual(list(K_KNOWN), parse_known(text))
