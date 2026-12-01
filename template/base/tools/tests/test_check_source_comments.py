# test_check_source_comments.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the source comments check (conformance row C13)."""

from __future__ import annotations

import unittest

from tools.check_source_comments import Source, check_source

K_TEST_SIZE = "small"
K_LICENCE = ("Licensed under the MIT License.",)
K_PYTHON = (
    "# mix.py",
    "# Acme - https://example.org/acme",
    "# Licensed under the MIT License.",
    '"""Mixes the channels."""',
)
K_EDGE = "/" + "*" * 74 + "/"
K_CPP = (
    K_EDGE,
    "/* mix.hpp */",
    K_EDGE,
    "/* Acme */",
    K_EDGE,
    "/* Licensed under the MIT License. */",
    K_EDGE,
    "",
    "/**",
    " * @file mix.hpp",
    " * @brief Declares the mixer.",
    " * @author A Person",
    " */",
)


def rules(key: str, lines: tuple[str, ...]) -> list[str]:
    """Returns the rule names reported on one file."""
    return [finding.split(": ")[1] for finding in check_source(Source(key, lines, K_LICENCE))]


class SourceCommentsTest(unittest.TestCase):
    """Tests check_source."""

    def test_files_in_shape_have_no_finding(self) -> None:
        """Accepts the Python header and the C++ box with its file block."""
        self.assertEqual(([], []), (rules("src/mix.py", K_PYTHON), rules("include/mix.hpp", K_CPP)))

    def test_each_departure_is_reported(self) -> None:
        """Reports a foreign name, a missing licence line or docstring, a bad box or file block."""
        cases = (
            ("src/mix.py", ("# other.py",) + K_PYTHON[1:], "rule_python_header"),
            ("src/mix.py", K_PYTHON[:2] + K_PYTHON[3:], "rule_python_header"),
            ("src/mix.py", K_PYTHON[:3], "rule_python_docstring"),
            ("include/mix.hpp", K_CPP[:5] + K_CPP[6:], "rule_cpp_licence"),
            ("include/mix.hpp", K_CPP[:7], "rule_cpp_file_block"),
            ("include/mix.hpp", K_CPP[:10] + K_CPP[11:], "rule_cpp_file_block"),
        )
        for key, lines, rule in cases:
            with self.subTest(rule=rule, lines=lines):
                self.assertEqual([rule], rules(key, lines))
