# test_case_file.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that a case text is read whole or refused."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.case_file import CaseUnreadableError, Scale, parse_case  # noqa: E402

K_TEST_SIZE = "small"


class CaseFileTest(unittest.TestCase):
    """Tests reading case text."""

    def test_parse_case_refuses_newer_format_when_version_is_two(self) -> None:
        """The text names version 2 and the reader knows 1."""
        with self.assertRaises(CaseUnreadableError):
            parse_case("format_version = 2\n", "case.toml")

    def test_grow_files_fills_each_asked_module_when_size_is_two(self) -> None:
        """Two of three rows are grown, and the two texts are taken in turn."""
        rows = tuple({"name": name} for name in ("ruler", "grid", "pen"))
        scale = Scale(rows, {"dirty": "<name>.py"}, {"dirty": ("first <name>", "second <name>")})
        self.assertEqual(
            scale.grow_files("dirty", 2),
            {"ruler.py": "first ruler", "grid.py": "second grid"},
        )


if __name__ == "__main__":
    unittest.main()
