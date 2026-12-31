# test_slash_source.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests telling code from comments and literals in C-like source."""

from __future__ import annotations

import unittest

from tools.slash_source import code_only, comments_of, without_comments

K_TEST_SIZE = "small"


class SlashSourceTest(unittest.TestCase):
    """Tests comments_of, without_comments and code_only."""

    def test_comment_marks_inside_a_literal_open_nothing(self) -> None:
        """Finds only the comment that is one, in each language."""
        cases = (
            ("a.cpp", 'auto a = "//"; char b = \'"\'; auto c = R"x(/* " )x"; // end'),
            ("a.ts", "const a = '//' + \"/*\" + `// ${b}`; // end"),
            ("a.rs", 'let a: &\'static str = r#"// " "#; let b = "a\n// b"; // end'),
        )
        for key, text in cases:
            with self.subTest(key=key):
                self.assertEqual([("// end",)], [found.lines for found in comments_of(key, text)])

    def test_comment_after_code_is_told_from_one_on_its_own_line(self) -> None:
        """Marks the first as trailing and gives each its line."""
        found = [(c.line, c.is_trailing) for c in comments_of("a.cpp", "int a; // x\n  /* y */")]

        self.assertEqual([(1, True), (2, False)], found)

    def test_blanked_text_keeps_every_place(self) -> None:
        """Blanks the comment, and with code_only the string, over the same columns."""
        text = 'f("a"); /* b\nc */ g();'

        self.assertEqual('f("a");     \n     g();', without_comments("a.cpp", text))
        self.assertEqual("f(   );     \n     g();", code_only("a.cpp", text))
