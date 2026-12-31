# test_permission.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests asking the owner before a backlog entry is opened."""

from __future__ import annotations

import unittest

from tools.backlog.entry import BacklogError
from tools.backlog.permission import ask_owner, origin_with, require_owner

K_TEST_SIZE = "small"


def refuse(question: str) -> bool:
    """Answers no."""
    return False


class AskOwnerTest(unittest.TestCase):
    """Tests ask_owner."""

    def test_only_a_typed_yes_allows(self) -> None:
        """Takes y and yes, and neither an empty line nor another word."""
        answers = {"y": True, " Yes ": True, "": False, "n": False, "sure": False}

        found = {
            answer: ask_owner("Open it?", at_terminal=lambda: True, read=lambda prompt: answer)
            for answer in answers
        }

        self.assertEqual(answers, found)

    def test_nobody_is_asked_without_a_terminal(self) -> None:
        """Refuses without reading a line."""

        def fail(prompt: str) -> str:
            raise AssertionError("asked")

        self.assertFalse(ask_owner("Open it?", at_terminal=lambda: False, read=fail))


class RequireOwnerTest(unittest.TestCase):
    """Tests require_owner and origin_with."""

    def test_refused_entry_raises_its_proposal(self) -> None:
        """Names the title, the end and the way to pass the owner's words on."""
        with self.assertRaises(BacklogError) as raised:
            require_owner("P3", "Tidy x", "x is tidy", "", refuse)

        for words in ('"Tidy x"', "x is tidy", "--approved"):
            self.assertIn(words, str(raised.exception))

    def test_owners_words_stand_in_for_the_question(self) -> None:
        """Passes a P2 with words, and refuses words on an entry that needs none."""
        require_owner("P2", "t", "d", "yes, open it", refuse)
        with self.assertRaises(BacklogError):
            require_owner("P1", "t", "d", "yes, open it", refuse)

    def test_origin_ends_with_the_last_words(self) -> None:
        """Keeps where the entry came from and replaces older words."""
        first = origin_with("toolchain", "yes")

        self.assertEqual("toolchain; approved: yes", first)
        self.assertEqual("toolchain; approved: lower it", origin_with(first, "lower it"))
        self.assertEqual("approved: yes", origin_with("", "yes"))
