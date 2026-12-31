# test_workspace.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the folder a session works in: its skills, its snapshot and the check of its task."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.workspace import Workspace  # noqa: E402

K_TEST_SIZE = "medium"


class WorkspaceTest(unittest.TestCase):
    """Creates workspaces below a temporary folder."""

    def setUp(self) -> None:
        """Creates a setup with one skill."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.setup = self.top / "setup"
        (self.setup / "skills").mkdir(parents=True)
        (self.setup / "skills" / "a.md").write_text("a", encoding="utf-8")

    def test_skills_are_in_the_folder_and_not_in_its_snapshot(self) -> None:
        """What a session is given is no part of its change."""
        desk = Workspace(self.top / "one", {"a.py": "a"}, setup=self.setup)
        self.assertTrue((desk.folder / ".claude" / "skills" / "a.md").is_file())
        self.assertEqual({"AGENTS.md", "CLAUDE.md", "a.py"}, set(desk.read_snapshot()))

    def test_second_session_cannot_take_the_folder_of_the_first(self) -> None:
        """The first one's work is what a review reads later."""
        Workspace(self.top / "one", {"a.py": "a"})
        with self.assertRaises(FileExistsError):
            Workspace(self.top / "one", {})

    def test_acceptance_sees_no_variable_of_the_owner(self) -> None:
        """The script imports what an agent wrote."""
        desk = Workspace(self.top / "one", {})
        with mock.patch.dict(os.environ, {"OWNER_TOKEN": "secret"}):
            self.assertTrue(desk.accepts("import os; assert 'OWNER_TOKEN' not in os.environ"))


if __name__ == "__main__":
    unittest.main()
