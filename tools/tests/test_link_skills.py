# test_link_skills.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the links into a harness's skill folder: what is made, replaced and removed, and what is kept."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "provision"))

from link_skills import K_HARNESSES, Harness, link, plan, skills  # noqa: E402

K_TEST_SIZE = "medium"


class LinkSkillsTest(unittest.TestCase):
    """Runs link and plan on a checkout of two skills and an empty harness folder."""

    def setUp(self) -> None:
        """Creates the checkout, one skill per root, and names the harness folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.root = self.top / "checkout"
        for name in ("skills/one", "sushisystems/two"):
            self.add_skill(name)
        self.harness = Harness("Test", self.top / "harness" / "skills")

    def add_skill(self, name: str) -> Path:
        """Creates a skill folder of the checkout and returns it."""
        folder = self.root / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(name, encoding="utf-8")
        return folder

    def linked(self) -> dict[str, str]:
        """Returns the text each entry of the harness folder leads to."""
        return {
            entry.name: (entry / "SKILL.md").read_text(encoding="utf-8")
            for entry in sorted(self.harness.folder.iterdir())
        }

    def test_every_skill_is_linked_once(self) -> None:
        """Links both roots, and finds nothing left to do on the second run."""
        wanted = skills(self.root)

        blocked = link(self.harness, wanted, self.root)

        self.assertEqual([], blocked)
        self.assertEqual({"one": "skills/one", "two": "sushisystems/two"}, self.linked())
        self.assertEqual(([], [], []), plan(self.harness.folder, wanted, self.root))

    def test_link_of_a_removed_skill_goes_and_its_folder_stays(self) -> None:
        """Removes the link alone: what it led to is the checkout's."""
        old = self.add_skill("skills/old")
        link(self.harness, skills(self.root), self.root)
        wanted = {name: path for name, path in skills(self.root).items() if name != "old"}

        link(self.harness, wanted, self.root)

        self.assertEqual({"one", "two"}, set(self.linked()))
        self.assertTrue((old / "SKILL.md").is_file())

    def test_link_of_a_moved_skill_is_made_again(self) -> None:
        """Leads to the new folder after the skill changed roots."""
        link(self.harness, skills(self.root), self.root)
        (self.root / "skills" / "one").rename(self.root / "sushisystems" / "one")

        link(self.harness, skills(self.root), self.root)

        self.assertEqual({"one": "skills/one", "two": "sushisystems/two"}, self.linked())
        self.assertEqual(([], [], []), plan(self.harness.folder, skills(self.root), self.root))

    def test_folder_and_link_of_others_are_reported_and_kept(self) -> None:
        """Touches neither a real folder with a skill's name nor a link that leads elsewhere."""
        real = self.harness.folder / "one"
        real.mkdir(parents=True)
        (real / "SKILL.md").write_text("mine", encoding="utf-8")
        elsewhere = self.top / "elsewhere" / "skills"
        foreign = Harness("Test", self.harness.folder)
        (elsewhere / "two").mkdir(parents=True)
        (elsewhere / "two" / "SKILL.md").write_text("theirs", encoding="utf-8")
        link(foreign, {"two": elsewhere / "two"}, self.top / "elsewhere")

        blocked = link(self.harness, skills(self.root), self.root)

        self.assertEqual(2, len(blocked))
        self.assertEqual({"one": "mine", "two": "theirs"}, self.linked())

    def test_claude_code_harness_uses_claude_skills_folder(self) -> None:
        """Registers Claude Code so link_skills installs into ~/.claude/skills."""
        self.assertIn(Harness("Claude Code", Path.home() / ".claude" / "skills"), K_HARNESSES)

    def test_codex_harness_uses_agents_skills_folder(self) -> None:
        """Registers Codex so link_skills installs into ~/.agents/skills."""
        self.assertIn(
            Harness("Codex, Gemini CLI, Copilot CLI", Path.home() / ".agents" / "skills"),
            K_HARNESSES,
        )

    def test_antigravity_harness_uses_gemini_config_skills_folder(self) -> None:
        """Registers Antigravity so link_skills installs into ~/.gemini/config/skills."""
        self.assertIn(
            Harness("Antigravity", Path.home() / ".gemini" / "config" / "skills"),
            K_HARNESSES,
        )

    def test_grok_build_harness_uses_grok_skills_folder(self) -> None:
        """Registers Grok Build so link_skills installs into ~/.grok/skills."""
        self.assertIn(Harness("Grok Build", Path.home() / ".grok" / "skills"), K_HARNESSES)


if __name__ == "__main__":
    unittest.main()
