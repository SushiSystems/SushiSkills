# test_check_docs_layout.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the documentation layout check (conformance row C9)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check_docs_layout import check_docs_layout

K_TEST_SIZE = "medium"
K_PAGES = {
    "docs/README.md": "[c](CONTRIBUTING.md) [s](DOCUMENTATION_STYLE_GUIDE.md) [b](BACKLOG.md)\n"
    "[d](design/README.md) [l](reference/CHANGELOG.md) [g](reference/GLOSSARY.md)\n",
    "docs/CONTRIBUTING.md": "x\n",
    "docs/DOCUMENTATION_STYLE_GUIDE.md": "x\n",
    "docs/BACKLOG.md": "x\n",
    "docs/design/README.md": "x\n",
    "docs/reference/CHANGELOG.md": "x\n",
    "docs/reference/GLOSSARY.md": "x\n",
    "docs/agent/2026_12_01_WORK/REPORT.md": "x\n",
}


class DocsLayoutTest(unittest.TestCase):
    """Tests check_docs_layout on a temporary repository."""

    def check(self, extra: dict[str, str], dropped: tuple[str, ...] = ()) -> list[str]:
        """Writes the pages, adds and drops some, and returns the findings."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for key, text in {**K_PAGES, **extra}.items():
                if key in dropped:
                    continue
                (root / key).parent.mkdir(parents=True, exist_ok=True)
                (root / key).write_text(text, encoding="utf-8")
            return check_docs_layout(root)

    def test_tree_reached_from_the_index_has_no_finding(self) -> None:
        """Accepts the required pages and a work folder that no link reaches."""
        self.assertEqual([], self.check({}))

    def test_each_page_out_of_the_tree_is_reported(self) -> None:
        """Reports a missing required page, an unknown folder, a bad name and an unlinked page."""
        cases = (
            ({}, ("docs/reference/GLOSSARY.md",), "docs/reference/GLOSSARY.md:1: rule_required"),
            ({"docs/notes/A.md": "x"}, (), "docs/notes/A.md:1: rule_tree"),
            ({"docs/guides/setup.md": "x"}, (), "docs/guides/setup.md:1: rule_tree"),
            ({"docs/guides/SETUP.md": "x"}, (), "docs/guides/SETUP.md:1: rule_reachable"),
        )
        for extra, dropped, expected in cases:
            with self.subTest(expected=expected):
                found = self.check(extra, dropped)
                self.assertTrue(found and found[0].startswith(expected), found)
