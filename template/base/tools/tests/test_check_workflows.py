# test_check_workflows.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the CI workflow check (conformance row C20)."""

from __future__ import annotations

import unittest

from tools.check_workflows import K_RULES, rule_any_workflow, without_comments

K_TEST_SIZE = "small"
K_PLATFORMS = ("windows-latest", "ubuntu-latest")
K_GOOD = "on: pull_request\nos: [windows-latest, ubuntu-latest]\n- run: python -m tools check\n"


def rules(text: str) -> list[str]:
    """Returns the rule names reported on a workflow's text."""
    return [
        finding.split(": ")[1]
        for rule in K_RULES
        for finding in rule(".github/workflows/ci.yml", text, K_PLATFORMS)
    ]


class WorkflowsTest(unittest.TestCase):
    """Tests the workflow rules."""

    def test_workflow_with_the_check_on_each_platform_is_accepted(self) -> None:
        """Reports nothing."""
        self.assertEqual([], rules(K_GOOD))

    def test_skipped_check_and_platform_are_reported(self) -> None:
        """Reports a workflow without the check command and one without Windows."""
        skipped = K_GOOD.replace("python -m tools check", "pytest")

        self.assertEqual(["rule_runs_check"], rules(skipped))
        self.assertEqual(["rule_platforms"], rules(K_GOOD.replace("windows-latest, ", "")))

    def test_repository_whose_workflows_leave_pull_requests_alone_is_reported(self) -> None:
        """Reports workflows none of which a pull request triggers, and no repository without any."""
        found = list(rule_any_workflow(("on: push\n",)))

        self.assertEqual((1, []), (len(found), list(rule_any_workflow(()))))
        self.assertEqual([], list(rule_any_workflow(("on: push\n", K_GOOD))))

    def test_comment_satisfies_no_rule(self) -> None:
        """Reports a platform that only a comment names."""
        text = K_GOOD.replace("windows-latest, ", "") + "# runs on windows-latest too\n"

        self.assertEqual(["rule_platforms"], rules(without_comments(text)))
