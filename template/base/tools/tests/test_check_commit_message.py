# test_check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the commit message check (conformance rows C6 and C11)."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.check_commit_message import check_message, has_backlog_line, rule_subject


K_TEST_SIZE = "small"


class BacklogLineTest(unittest.TestCase):
    """Tests has_backlog_line."""

    def test_each_form_is_accepted(self) -> None:
        """Accepts ids and a reasoned none."""
        for line in ("Backlog: B-1", "Backlog: B-1, B-2", "Backlog: none (typo)"):
            with self.subTest(line=line):
                self.assertTrue(has_backlog_line(f"docs: x\n\n{line}\n"))

    def test_trailer_and_comment_may_follow(self) -> None:
        """Looks past git trailers and comments."""
        message = "docs: x\n\nBacklog: B-1\n\nCo-Authored-By: A <a@x.org>\n# c\n"

        self.assertTrue(has_backlog_line(message))

    def test_missing_or_reasonless_line_is_refused(self) -> None:
        """Refuses anything else."""
        for message in ("docs: x\n", "x\n\nBacklog: none\n", "Backlog: B-1\n\nmore\n"):
            with self.subTest(message=message):
                self.assertFalse(has_backlog_line(message))

    def test_docs_and_tests_lines_may_follow(self) -> None:
        """Accepts the lines the commit rules put after the Backlog line."""
        message = "fix: x\n\nBacklog: B-1\nDocs: a unchanged (r)\nTests: none (r)\n"

        self.assertTrue(has_backlog_line(message))

    def test_subjects_git_writes_are_accepted(self) -> None:
        """Lets a merge and a revert through."""
        for message in ("Merge branch 'x'\n", 'Revert "docs: x"\n'):
            with self.subTest(message=message):
                self.assertTrue(has_backlog_line(message))


class SubjectTest(unittest.TestCase):
    """Tests rule_subject."""

    def test_typed_scoped_subject_is_accepted(self) -> None:
        """Accepts a type, a scope, a break mark and a lower-case clause."""
        for subject in ("fix(backlog): keep the next id", "feat(cli)!: drop the --old flag"):
            with self.subTest(subject=subject):
                self.assertEqual([], list(rule_subject(f"{subject}\n\nBacklog: B-1\n")))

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

    def test_message_reports_its_subject_and_its_missing_backlog_line(self) -> None:
        """Returns one problem per refused rule, in rule order."""
        root = Path(__file__).resolve().parent

        problems = check_message("Fixed it\n", root, [])

        self.assertEqual(2, len(problems))
        self.assertTrue(problems[0].startswith("the subject is"))
