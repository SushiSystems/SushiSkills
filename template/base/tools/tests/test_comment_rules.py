# test_comment_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading the comments of a file and the rules over them."""

from __future__ import annotations

import unittest

from tools.comment_rules import read_comments, rule_comment_run, rule_history

K_TEST_SIZE = "small"


class CommentRulesTest(unittest.TestCase):
    """Tests read_comments and the run rule."""

    def test_block_comment_lines_are_read_until_it_closes(self) -> None:
        """Reads the lines inside a block and none after it."""
        lines = ("/* Holds", "   the list. */", "int a;")

        found = read_comments(lines, 0, python=False)

        self.assertEqual([1, 2], [number for number, _ in found.lines])

    def test_comments_apart_are_no_run(self) -> None:
        """Accepts two line comments with code between them."""
        comments = read_comments(("# a", "x = 1", "# b"), 0, python=True)

        self.assertEqual([], list(rule_comment_run(comments)))

    def test_history_is_told_from_a_description_of_behaviour(self) -> None:
        """Reports wording about the past and accepts what only reads like it."""
        lines = (
            "# Fixed in v1.2.",
            "x = 1",
            "# Says when the key was changed.",
            "y = 2",
            "# A name fixed in code.",
        )

        found = rule_history(read_comments(lines, 0, python=True))

        self.assertEqual([1], [number for number, _ in found])
