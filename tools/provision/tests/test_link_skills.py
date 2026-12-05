# test_link_skills.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the skill linker on a sample checkout and harness folder."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import link_skills  # noqa: E402


class TestLinkSkills(unittest.TestCase):
    """The plan and the link of one harness folder against a sample checkout."""

    K_TEST_SIZE = "small"

    def setUp(self) -> None:
        self._scratch = tempfile.TemporaryDirectory()
        base = Path(self._scratch.name).resolve()
        self.root = base / "checkout"
        skill = self.root / "skills" / "alpha"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("# Alpha\n", encoding="utf-8")
        (self.root / "skills" / "notes").mkdir()
        self.harness = link_skills.Harness("Sample", base / "harness")
        self.wanted = {"alpha": skill}

    def tearDown(self) -> None:
        self._scratch.cleanup()

    def test_a_folder_without_skill_md_is_not_a_skill(self) -> None:
        self.assertEqual(list(link_skills.skills(self.root)), ["alpha"])

    def test_link_makes_every_missing_link_and_then_plans_nothing(self) -> None:
        link_skills.link(self.harness, self.wanted, self.root)
        self.assertEqual(link_skills.plan(self.harness.folder, self.wanted, self.root), ([], [], []))

    def test_a_link_into_the_checkout_whose_skill_is_gone_is_stale(self) -> None:
        link_skills.link(self.harness, self.wanted, self.root)
        self.assertEqual(link_skills.plan(self.harness.folder, {}, self.root), ([], ["alpha"], []))

    def test_a_real_folder_is_reported_and_kept(self) -> None:
        (self.harness.folder / "alpha").mkdir(parents=True)
        blocked = link_skills.link(self.harness, self.wanted, self.root)
        self.assertEqual(len(blocked), 1)
        self.assertTrue((self.harness.folder / "alpha").is_dir())


if __name__ == "__main__":
    unittest.main()
