# test_skill_setup.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that a commit of the skills becomes the .claude folder of a project."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.provenance import CommitUnknownError, resolve_commit  # noqa: E402
from contamination.skill_setup import export_setup  # noqa: E402

K_TEST_SIZE = "medium"
K_FILES = {
    "skills/one/SKILL.md": "one",
    "skills/README.md": "left out",
    "sushisystems/two/SKILL.md": "two",
    "claude/CLAUDE.md": "rules",
    "claude/hooks/session_start.txt": "start",
    "claude/hooks/prompt_submit.txt": "prompt",
    "claude/hooks/remind_doctrine.py": "left out",
}


class SkillSetupTest(unittest.TestCase):
    """Exports from a repository of one commit."""

    def setUp(self) -> None:
        """Creates the repository, commits its files and edits one afterwards."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "repository"
        for path, text in K_FILES.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        identity = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
        for arguments in (["init", "-q"], ["add", "."], [*identity, "commit", "-qm", "test: one"]):
            subprocess.run(["git", *arguments], cwd=self.root, check=True, capture_output=True)
        (self.root / "skills" / "one" / "SKILL.md").write_text("edited", encoding="utf-8")

    def test_export_holds_the_commit_and_not_the_edit(self) -> None:
        """Puts the skills of both roots side by side, with the text the commit had."""
        setup = export_setup(self.root, resolve_commit(self.root, "HEAD"), self.root.parent / "setup")
        found = {
            path.relative_to(setup).as_posix(): path.read_text(encoding="utf-8")
            for path in setup.rglob("*")
            if path.is_file() and path.name != "settings.json"
        }
        self.assertEqual(
            {
                "skills/one/SKILL.md": "one",
                "skills/two/SKILL.md": "two",
                "hooks/CLAUDE.md": "rules",
                "hooks/session_start.txt": "start",
                "hooks/prompt_submit.txt": "prompt",
            },
            found,
        )
        settings = json.loads((setup / "settings.json").read_text(encoding="utf-8"))
        printed = [hook["command"] for hook in settings["hooks"]["SessionStart"][0]["hooks"]]
        self.assertEqual(
            [
                f'cat "{setup.as_posix()}/hooks/CLAUDE.md"',
                'cat "$CLAUDE_PROJECT_DIR/AGENTS.md"',
                f'cat "{setup.as_posix()}/hooks/session_start.txt"',
            ],
            printed,
        )

    def test_unknown_commit_is_refused(self) -> None:
        """A misspelt commit must not fall back to the present text."""
        with self.assertRaises(CommitUnknownError):
            resolve_commit(self.root, "nothing")


if __name__ == "__main__":
    unittest.main()
