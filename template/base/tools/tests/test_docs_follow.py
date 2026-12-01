# test_docs_follow.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests finding the pages a commit leaves behind (conformance row C11)."""

from __future__ import annotations

import unittest

from tools.docs_follow import pages_left_behind

K_TEST_SIZE = "small"
K_DESCRIPTIONS = {
    "docs/guides/AUDIO.md": ("source/audio",),
    "docs/guides/ALL.md": ("source/main*.py",),
}


class DocsFollowTest(unittest.TestCase):
    """Tests pages_left_behind."""

    def test_page_of_a_changed_file_is_left_behind(self) -> None:
        """Names the page whose folder holds the change and the page whose glob matches it."""
        found = pages_left_behind(K_DESCRIPTIONS, ["source/audio/mix.py", "source/main.py"], "x")

        self.assertEqual(["docs/guides/ALL.md", "docs/guides/AUDIO.md"], found)

    def test_staged_page_or_docs_line_excuses_it(self) -> None:
        """Accepts the page in the commit, or a Docs line naming it with a reason."""
        cases = (
            (["source/audio/mix.py", "docs/guides/AUDIO.md"], "x"),
            (["source/audio/mix.py"], "x\n\nDocs: docs/guides/AUDIO.md unchanged (rename only)"),
        )
        for changed, message in cases:
            with self.subTest(message=message):
                self.assertEqual([], pages_left_behind(K_DESCRIPTIONS, changed, message))

    def test_docs_line_without_a_reason_excuses_nothing(self) -> None:
        """Keeps the page when the Docs line gives no reason."""
        message = "x\n\nDocs: docs/guides/AUDIO.md unchanged"

        self.assertEqual(
            ["docs/guides/AUDIO.md"],
            pages_left_behind(K_DESCRIPTIONS, ["source/audio/a.py"], message),
        )
