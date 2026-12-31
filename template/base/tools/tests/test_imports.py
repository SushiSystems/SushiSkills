# test_imports.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading the imports of each language."""

from __future__ import annotations

import unittest

from tools.imports import read_imports

K_TEST_SIZE = "small"


class ImportsTest(unittest.TestCase):
    """Tests read_imports."""

    def test_each_form_of_an_import_is_read(self) -> None:
        """Returns the full name of every import of a file."""
        cases = (
            ("a.py", "import a.b as c, d\nfrom e import f, g", ["a.b", "d", "e.f", "e.g"]),
            ("a.rs", "use a::{self, b::{C, D as E}};", ["a::self", "a::b::C", "a::b::D"]),
            (
                "m/a.ts",
                "import a from 'a';\nimport './b';\nexport * from \"c\";\nawait import('../d');",
                ["a", "m/b", "c", "d"],
            ),
            ("a.cpp", '#include <a>\n  # include "b/c.hpp"', ["a", "b/c.hpp"]),
        )
        for key, text, names in cases:
            with self.subTest(key=key):
                self.assertEqual(names, [name for _, name in read_imports(key, text)])

    def test_file_of_another_kind_imports_nothing(self) -> None:
        """Reads no page as source."""
        self.assertEqual([], list(read_imports("a.md", "import a")))
