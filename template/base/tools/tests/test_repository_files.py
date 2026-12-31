# test_repository_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests listing the files the checkers read."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.repository_files import is_under, list_files, normal_path

K_TEST_SIZE = "medium"


class RepositoryFilesTest(unittest.TestCase):
    """Tests list_files and is_under."""

    def test_foreign_and_excluded_folders_are_left_out(self) -> None:
        """Lists the suffix's files outside build/, node_modules/ and an excluded folder."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for key in ("a.md", "b.py", "build/c.md", "node_modules/d.md", "vendor/e.md", "f/g.md"):
                (root / key).parent.mkdir(parents=True, exist_ok=True)
                (root / key).write_text("x", encoding="utf-8")
            (root / "tools").mkdir()
            (root / "tools" / "steps.toml").write_text('exclude = ["vendor"]\n', encoding="utf-8")

            found = list_files(root, (".md",))

        self.assertEqual(["a.md", "f/g.md"], found)

    def test_path_is_read_as_git_writes_it(self) -> None:
        """Turns a Windows path, a leading `./` and an ending slash into one form."""
        forms = (".\\src\\a", "./src/a/", " src//a ", "src/b/../a")

        self.assertEqual({"src/a"}, {normal_path(form) for form in forms})
        self.assertEqual(["", ""], [normal_path(form) for form in (".", "")])

    def test_folder_holds_itself_and_its_files_only(self) -> None:
        """Tells a file inside a folder from one whose name only starts like it."""
        cases = (("src/a.py", "src", True), ("src", "src/", True), ("srcx/a.py", "src", False))
        for key, folder, expected in cases:
            with self.subTest(key=key):
                self.assertEqual(expected, is_under(key, folder))
