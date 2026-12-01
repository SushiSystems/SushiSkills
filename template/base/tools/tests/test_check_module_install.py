# test_check_module_install.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the module install check (conformance row C22)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check_module_install import check_module_install

K_TEST_SIZE = "medium"
K_SETTINGS = (
    '[module]\nmanifest = "module.toml"\ndeclaration = "deps.toml"\nworkspace_tool = "hub"\n'
)


class ModuleInstallTest(unittest.TestCase):
    """Tests check_module_install on a temporary repository."""

    def check(self, files: dict[str, str]) -> list[str]:
        """Writes the files and returns the findings."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for key, text in files.items():
                (root / key).parent.mkdir(parents=True, exist_ok=True)
                (root / key).write_text(text, encoding="utf-8")
            return check_module_install(root)

    def test_repository_that_is_no_module_is_not_checked(self) -> None:
        """Reports nothing without a [module] table."""
        self.assertEqual([], self.check({"tools/steps.toml": "exclude = []\n"}))

    def test_module_without_its_elements_is_reported(self) -> None:
        """Reports the missing declaration and the missing second install heading."""
        found = self.check(
            {
                "tools/steps.toml": K_SETTINGS,
                "module.toml": "x",
                "README.md": "# M\n\n### Standalone\n",
            }
        )

        self.assertEqual(
            [
                "deps.toml:1: rule_element_files: the module's declaration is missing",
                "README.md:1: rule_install_headings: needs the heading With hub",
            ],
            found,
        )
