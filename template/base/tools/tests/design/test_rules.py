# test_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the design check (conformance row C8)."""

from __future__ import annotations

import unittest

from tools.design.rules import K_TOPIC_RULES, rule_one_owner
from tools.design.topic import Topic

K_TEST_SIZE = "small"
K_GOOD = (
    "# Audio",
    "",
    "**Status:** Open — phase 1 planned",
    "**About:** Mixing.",
    "**Modules:** `source/audio`",
    "",
    "## Problem",
    "## Solution",
    "## Literature review",
    "## Design",
    "## Phases",
    "",
    "| Id | Phase | State |",
    "| --- | --- | --- |",
    "| 1 | Mix | planned |",
    "",
    "## Open questions",
)


def findings(lines: tuple[str, ...]) -> list[str]:
    """Returns the rule names every topic rule reports on a document."""
    read = Topic("AUDIO", "docs/design/AUDIO/README.md", lines)
    return [finding.split(": ")[1] for rule in K_TOPIC_RULES for finding in rule(read)]


class DesignRulesTest(unittest.TestCase):
    """Tests the topic rules and rule_one_owner."""

    def test_topic_in_format_has_no_finding(self) -> None:
        """Accepts the six sections, a status, a Modules line and a known phase state."""
        self.assertEqual([], findings(K_GOOD))

    def test_each_departure_from_the_format_is_reported(self) -> None:
        """Reports a seventh section, a bad status, no Modules line and an unknown phase state."""
        cases = (
            (K_GOOD + ("## Notes",), "rule_sections"),
            (tuple(line.replace("Open —", "Draft:") for line in K_GOOD), "rule_status"),
            (
                tuple(line for line in K_GOOD if not line.startswith("**Modules")),
                "rule_modules_line",
            ),
            (tuple(line.replace("planned |", "done |") for line in K_GOOD), "rule_phase_table"),
            (tuple(line.replace("| 1 |", "| P1 |") for line in K_GOOD), "rule_phase_table"),
            (tuple(line.replace("`source/audio`", "none") for line in K_GOOD if "About" not in line), "rule_about"),
            (tuple(line.replace("planned |", "verified |") for line in K_GOOD), "rule_shipped"),
        )
        for lines, rule in cases:
            with self.subTest(rule=rule):
                self.assertEqual([rule], findings(lines))

    def test_each_status_form_is_accepted_only_as_written(self) -> None:
        """Accepts a dated closing status and refuses one without its date."""
        closed = tuple(line.replace("planned |", "verified |") for line in K_GOOD)
        cases = (
            ("Shipped — 2026-09-15. Kept.", []),
            ("Shipped — done", ["rule_status"]),
        )
        for status, expected in cases:
            with self.subTest(status=status):
                lines = tuple(
                    f"**Status:** {status}" if line.startswith("**Status") else line
                    for line in closed
                )
                self.assertEqual(expected, findings(lines))

    def test_headings_and_tables_inside_a_fence_are_not_read(self) -> None:
        """Ignores a `##` line and a table quoted in a code block."""
        lines = K_GOOD + ("```", "## Notes", "| 9 | x | done |", "```")

        self.assertEqual([], findings(lines))

    def test_module_two_topics_name_is_reported(self) -> None:
        """Reports the second topic that names a module."""
        names = ("AUDIO", "MIXER")
        topics = [Topic(name, f"docs/design/{name}/README.md", K_GOOD) for name in names]

        found = list(rule_one_owner(topics))

        self.assertEqual(
            [
                "docs/design/MIXER/README.md:5: rule_one_owner: "
                "module source/audio is owned by AUDIO already"
            ],
            found,
        )
