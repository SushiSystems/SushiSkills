# test_check_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the page rules of check_repository (conformance rows C10 and C12)."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.check_repository import (
    K_CHANGELOG,
    Page,
    rule_changelog,
    rule_cited_paths,
    rule_describes,
    rule_length,
    rule_links,
    rule_skill,
)

K_HERE = Path(__file__).resolve().parent


K_GOOD_ENTRY = "- 2026-09-15 — matter: Reserved the list (`list.hpp`)."


def changelog(*lines: str) -> Page:
    """Returns a changelog page holding the given lines."""
    return Page(K_HERE, K_CHANGELOG, ("# Changelog", "") + lines)


K_TEST_SIZE = "small"


class CheckRepositoryTest(unittest.TestCase):
    """Tests each rule."""

    def test_page_over_its_length_is_reported_by_kind(self) -> None:
        """Holds a root README to 120 lines, a design to 400 and leaves the changelog alone."""
        cases = (
            ("README.md", 121, 1),
            ("docs/design/AUDIO/README.md", 401, 1),
            ("docs/guides/AUDIO.md", 600, 0),
            ("source/audio/README.md", 801, 1),
            (K_CHANGELOG, 2000, 0),
        )
        for key, lines, expected in cases:
            with self.subTest(key=key):
                found = list(rule_length(Page(K_HERE, key, ("x",) * lines)))
                self.assertEqual(expected, len(found))

    def test_skill_name_unlike_its_folder_is_reported(self) -> None:
        """Reports the name line."""
        lines = ("---", "name: b", "description: Use when x", "---")

        self.assertEqual(1, len(list(rule_skill(Page(K_HERE, "skills/a/SKILL.md", lines)))))

    def test_skill_without_a_description_is_reported(self) -> None:
        """Reports an empty description and accepts any wording."""
        empty = ("---", "name: a", "description:", "---")
        worded = ("---", "name: a", "description: Writes x.", "---")

        self.assertEqual(1, len(list(rule_skill(Page(K_HERE, "skills/a/SKILL.md", empty)))))
        self.assertEqual([], list(rule_skill(Page(K_HERE, "skills/a/SKILL.md", worded))))

    def test_only_a_missing_relative_target_is_reported(self) -> None:
        """Ignores existing files, web links and code spans."""
        line = "[a](__init__.py) [b](no.md) [c](https://example.org) `[d](code.md)`"

        found = list(rule_links(Page(K_HERE, "page.md", (line,))))

        self.assertEqual(["page.md:1: rule_links: broken link no.md"], found)

    def test_cited_path_that_is_gone_is_reported(self) -> None:
        """Reports a path under an entry of the root; passes over any other text in code."""
        lines = (
            "`backlog/absent.py`",
            "`backlog/test_store.py`, `backlog/`, `other/absent.py`, `backlog/<name>.py`, `a|b`",
            "```",
            "`backlog/absent.py`",
            "```",
        )

        found = [*rule_cited_paths(Page(K_HERE, "page.md", lines))]
        exempt = [*rule_cited_paths(Page(K_HERE, "docs/design/A/README.md", lines))]

        message = "page.md:1: rule_cited_paths: cites a missing path backlog/absent.py"
        self.assertEqual(([message], []), (found, exempt))

    def test_cited_path_that_climbs_from_its_page_is_passed_over(self) -> None:
        """Passes over a path that starts at the page's parent, not at an entry of the root."""
        found = [*rule_cited_paths(Page(K_HERE, "docs/a/README.md", ("`../data/absent.tsv`",)))]

        self.assertEqual([], found)

    def test_describes_line_citing_a_missing_path_is_reported(self) -> None:
        """Reports the missing path and accepts an existing file and a matching glob."""
        line = "**Describes:** `__init__.py`, `test_*.py`, `absent.py`"

        found = list(rule_describes(Page(K_HERE, "page.md", ("# Page", "", line))))

        self.assertEqual(["page.md:3: rule_describes: describes a missing path absent.py"], found)

    def test_target_outside_the_repository_is_reported_without_a_lookup(self) -> None:
        """Reports an existing file outside the root as leaving it."""
        line = "[a](../test_run_steps.py) [b](../../nothing.md)"

        found = list(rule_links(Page(K_HERE, "page.md", (line,))))

        self.assertEqual(
            [
                "page.md:1: rule_links: link leaves the repository: ../test_run_steps.py",
                "page.md:1: rule_links: link leaves the repository: ../../nothing.md",
            ],
            found,
        )

    def test_well_formed_changelog_is_accepted(self) -> None:
        """Reports nothing for entries newest first under the two allowed sections."""
        page = changelog(
            "## Unreleased",
            "",
            K_GOOD_ENTRY,
            "- 2026-09-14 — repo: Added the hooks (`tools/hooks/`, `AGENTS.md`).",
            "",
            "## v0.3.0 — 2026-09-01",
            "",
            "- 2026-08-28 — render: Fixed the exposure (`star.vert`).",
        )

        self.assertEqual([], list(rule_changelog(page)))

    def test_each_malformed_entry_is_reported(self) -> None:
        """Reports one finding per bad entry."""
        entries = (
            "- 2026-09-15 matter: Reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: Reserved the list.",
            "- 2026-13-15 — matter: Reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: Reserved the list (`a`, `b`, `c`, `d`, `e`, `f`).",
            "- 2026-09-15 — matter: Reserved " + "x" * 240 + " (`list.hpp`).",
            "* 2026-09-15 — matter: Reserved the list (`list.hpp`).",
        )
        for entry in entries:
            with self.subTest(entry=entry):
                found = list(rule_changelog(changelog("## Unreleased", entry)))
                self.assertEqual(1, len(found), found)

    def test_older_entry_above_a_newer_one_is_reported(self) -> None:
        """Reports the newer entry, which is out of order."""
        page = changelog(
            "## Unreleased",
            "- 2026-09-14 — repo: Added the hooks (`tools/hooks/`).",
            K_GOOD_ENTRY,
        )

        found = list(rule_changelog(page))

        self.assertEqual(
            ["docs/reference/CHANGELOG.md:5: rule_changelog: entries are newest first"], found
        )

    def test_missing_unreleased_section_is_reported(self) -> None:
        """Reports the first section when it is a release."""
        page = changelog("## v0.2.0 — 2026-08-01", K_GOOD_ENTRY)

        self.assertEqual(1, len(list(rule_changelog(page))))

    def test_bad_release_heading_and_old_release_are_reported(self) -> None:
        """Reports a heading without its date and a second release kept."""
        page = changelog("## Unreleased", "## v0.3.0", "## v0.2.0 — 2026-08-01")

        self.assertEqual(2, len(list(rule_changelog(page))))

    def test_other_pages_are_not_read_as_a_changelog(self) -> None:
        """Ignores any page but the changelog."""
        page = Page(K_HERE, "docs/README.md", ("## Anything", "- a list item"))

        self.assertEqual([], list(rule_changelog(page)))
