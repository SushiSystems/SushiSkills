# test_settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading the settings from tools/steps.toml."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.settings import read_list, read_table

K_TEST_SIZE = "medium"


class SettingsTest(unittest.TestCase):
    """Tests read_table and read_list."""

    def test_set_and_unset_values_are_read(self) -> None:
        """Returns a set table and array, and empty ones for names the file lacks."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tools").mkdir()
            text = 'exclude = ["vendor"]\n[ci]\nplatforms = ["ubuntu-latest"]\n'
            (root / "tools" / "steps.toml").write_text(text, encoding="utf-8")

            read = (read_list(root, "exclude"), read_table(root, "ci"), read_table(root, "module"))

        self.assertEqual((["vendor"], {"platforms": ["ubuntu-latest"]}, {}), read)

    def test_byte_order_mark_is_not_part_of_the_text(self) -> None:
        """Reads the settings of a file an editor saved with a mark."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tools").mkdir()
            data = b"\xef\xbb\xbfexclude = ['vendor']\n"
            (root / "tools" / "steps.toml").write_bytes(data)

            self.assertEqual(["vendor"], read_list(root, "exclude"))

    def test_repository_without_settings_reads_empty(self) -> None:
        """Returns empty values when tools/steps.toml is absent."""
        with tempfile.TemporaryDirectory() as folder:
            read = (read_list(Path(folder), "exclude"), read_table(Path(folder), "ci"))

        self.assertEqual(([], {}), read)
