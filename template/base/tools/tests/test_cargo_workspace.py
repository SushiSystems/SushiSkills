# test_cargo_workspace.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the reader of the Cargo workspace."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.cargo_workspace import read_packages

K_TEST_SIZE = "medium"
K_PACKAGE = '[package]\nname = "{}"\n'


def folders(files: dict[str, str]) -> list[str]:
    """Returns the folders of the packages read from a tree with these files."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for key, text in files.items():
            path = root / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return [package.folder for package in read_packages(root)]


class CargoWorkspaceTest(unittest.TestCase):
    """Tests which packages a repository holds."""

    def test_tree_without_a_manifest_holds_no_package(self) -> None:
        """Returns nothing outside a Cargo repository."""
        self.assertEqual([], folders({"tests/data/case.rs": ""}))

    def test_single_package_is_the_root(self) -> None:
        """Returns the root for a repository with no workspace."""
        self.assertEqual(["."], folders({"Cargo.toml": K_PACKAGE.format("one")}))

    def test_patterns_name_members_and_exclude_leaves_them_out(self) -> None:
        """Expands a pattern, skips a folder without a manifest and an excluded one."""
        files = {
            "Cargo.toml": '[workspace]\nmembers = ["crates/*"]\nexclude = ["crates/old"]\n',
            "crates/a/Cargo.toml": K_PACKAGE.format("a"),
            "crates/b/Cargo.toml": K_PACKAGE.format("b"),
            "crates/old/Cargo.toml": K_PACKAGE.format("old"),
            "crates/notes/readme.md": "",
        }

        self.assertEqual(["crates/a", "crates/b"], folders(files))


if __name__ == "__main__":
    unittest.main()
