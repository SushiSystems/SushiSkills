# test_markdown.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading the lines, the links and the cells of a page."""

from __future__ import annotations

import unittest

from tools.markdown import body_lines, relative_links, table_cells

K_TEST_SIZE = "small"


class MarkdownTest(unittest.TestCase):
    """Tests body_lines, relative_links and table_cells."""

    def test_fence_closes_at_its_own_mark_only(self) -> None:
        """Keeps a shorter fence and the other mark inside a block."""
        lines = ("a", "````md", "```", "~~~", "b", "````", "c", "~~~", "d", "~~~", "e")

        self.assertEqual([(1, "a"), (7, "c"), (11, "e")], list(body_lines(lines)))

    def test_link_outside_code_to_the_repository_is_read(self) -> None:
        """Leaves out a link in a fence, in a code span, to a site and to a heading."""
        lines = (
            "[a](A.md#part) and `[b](B.md)`",
            "```",
            "[c](C.md)",
            "```",
            "[d](https://example.com) [e](#part) [f](../F.md)",
        )

        self.assertEqual([(1, "A.md"), (5, "../F.md")], list(relative_links(lines)))

    def test_row_is_its_trimmed_cells(self) -> None:
        """Reads an empty cell as an empty string."""
        self.assertEqual(("a", "", "c"), table_cells("| a |  | c |"))
