# test_check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the commit message check (conformance rows C6 and C11)."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.check_commit_message import check_message, rule_subject


K_TEST_SIZE = "small"


class SubjectTest(unittest.TestCase):
    """Tests rule_subject."""

    def test_typed_scoped_subject_is_accepted(self) -> None:
        """Accepts a type, a scope, a break mark and a lower-case clause."""
        for subject in ("fix(backlog): keep the next id", "feat(cli)!: drop the --old flag"):
            with self.subTest(subject=subject):
                self.assertEqual([], list(rule_subject(f"{subject}\n")))

    def test_subjects_git_writes_are_accepted(self) -> None:
        """Lets a merge and a revert through."""
        for message in ("Merge branch 'x'\n", 'Revert "docs: x"\n'):
            with self.subTest(message=message):
                self.assertEqual([], list(rule_subject(message)))

    def test_each_subject_out_of_grammar_is_refused(self) -> None:
        """Refuses no scope, an unknown type, a capital, a final period and 72 characters."""
        subjects = (
            "fix: keep the id",
            "update(cli): keep the id",
            "fix(cli): Keep the id",
            "fix(cli): keep the id.",
            "fix(cli): " + "k" * 62,
        )
        for subject in subjects:
            with self.subTest(subject=subject):
                self.assertEqual(1, len(list(rule_subject(subject + "\n"))))


class CheckMessageTest(unittest.TestCase):
    """Tests check_message."""

    def test_message_reports_its_subject(self) -> None:
        """Returns the problem of a refused subject."""
        root = Path(__file__).resolve().parent

        problems = check_message("Fixed it\n", root, [])

        self.assertEqual(1, len(problems))
        self.assertTrue(problems[0].startswith("the subject is"))
