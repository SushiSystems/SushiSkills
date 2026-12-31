# test_check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the commit message check (conformance rows C6 and C11)."""

from __future__ import annotations

import contextlib
import io
import unittest

from tools.check_commit_message import check_message, main, rule_subject, rule_tests
from tools.tests.git_repository import GitRepositoryCase

K_TEST_SIZE = "medium"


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


class TestsRuleTest(unittest.TestCase):
    """Tests rule_tests."""

    def test_fix_without_a_test_or_a_reason_is_refused(self) -> None:
        """Refuses a fix that stages source alone."""
        self.assertEqual(1, len(list(rule_tests("fix(cli): keep the id\n", ["source/a.py"]))))

    def test_a_staged_test_a_reason_or_another_type_is_accepted(self) -> None:
        """Accepts a test file, a Tests line with a reason and a refactor."""
        cases = (
            ("feat(cli): add the flag\n", ["tests/test_a.py"]),
            ("fix(cli): keep the id\n\nTests: none (message text only)\n", ["source/a.py"]),
            ("refactor(cli): split the parser\n", ["source/a.py"]),
        )
        for message, changed in cases:
            with self.subTest(message=message):
                self.assertEqual([], list(rule_tests(message, changed)))


class CheckMessageTest(GitRepositoryCase):
    """Tests check_message and main."""

    def refusals(self, message: str) -> str:
        """Returns what the hook prints for a message."""
        path = self.root / ".git" / "COMMIT_EDITMSG"
        path.write_text(message, encoding="utf-8")
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            main(self.root, [str(path)])
        return error.getvalue()

    def test_amend_of_a_tested_feature_is_accepted(self) -> None:
        """Judges a reworded commit by the test it holds and not by the empty change over it."""
        self.commit("source/a.py", "x = 1\n")
        self.commit("tests/test_a.py", "x = 1\n")

        self.assertEqual("", self.refusals("feat(core): add the value\n"))

    def test_merge_answers_for_its_subject_only(self) -> None:
        """Asks no test and no page of what a merge brings in."""
        self.commit("a.txt", "a")
        self.git("checkout", "-q", "-b", "side")
        self.commit("source/a.py", "x = 1\n")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "--no-commit", "side")

        self.assertEqual("", self.refusals("feat(core): bring the value\n"))
        self.assertIn("the subject is", self.refusals("Bring the value\n"))

    def test_message_reports_its_subject(self) -> None:
        """Returns the problem of a refused subject."""
        self.commit("a.txt", "a")

        problems = check_message("Fixed it\n", self.root, "HEAD")

        self.assertEqual(1, len(problems))
        self.assertTrue(problems[0].startswith("the subject is"))
