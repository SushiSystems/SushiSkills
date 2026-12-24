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
    "# Copyright (c) 2026-present A Holder",
    "# Licensed under the MIT License.",
    "# See LICENSE.",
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


K_RUST = (
    "// mix.rs",
    "// Acme - https://example.org/acme",
    "// Copyright (c) 2026-present A Holder",
    "// Licensed under the MIT License.",
    "// See LICENSE.",
    "//! Mixes the channels.",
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
            ("src/mix.py", K_PYTHON[:3] + K_PYTHON[4:], "rule_python_header"),
            ("src/mix.py", K_PYTHON[:5], "rule_python_docstring"),
            ("src/mix.rs", ("// other.rs",) + K_RUST[1:], "rule_rust_licence"),
            ("src/mix.rs", K_RUST[:5], "rule_rust_file_block"),
            ("include/mix.hpp", K_CPP[:5] + K_CPP[6:], "rule_cpp_licence"),
            ("include/mix.hpp", K_CPP[:7], "rule_cpp_file_block"),
            ("include/mix.hpp", K_CPP[:10] + K_CPP[11:], "rule_cpp_file_block"),
        )
        for key, lines, rule in cases:
            with self.subTest(rule=rule, lines=lines):
                self.assertEqual([rule], rules(key, lines))

    def test_rust_file_and_typescript_box_in_shape_have_no_finding(self) -> None:
        """Accepts the Rust header and a TypeScript file opening like a C++ one."""
        script = tuple(line.replace("mix.hpp", "mix.ts") for line in K_CPP)

        self.assertEqual(([], []), (rules("src/mix.rs", K_RUST), rules("src/mix.ts", script)))

    def test_each_comment_rule_reports_below_the_licence(self) -> None:
        """Reports a tag, a history word, a separator, a paragraph and a long symbol block."""
        cases = (
            ("src/mix.rs", K_RUST + ("", "// TODO: trim")),
            ("src/mix.rs", K_RUST + ("", "// The list was previously sorted.")),
            ("src/mix.rs", K_RUST + ("", "// --------")),
            ("src/mix.rs", K_RUST + ("", "// One line", "// and another.")),
            ("src/mix.rs", K_RUST + ("",) + ("/// Holds it.",) * 9),
            ("src/mix.py", K_PYTHON + ("", "# One line", "# and another.")),
        )
        for key, lines in cases:
            with self.subTest(lines=lines[len(K_PYTHON) :]):
                self.assertEqual(["rule_comments"], rules(key, lines))

    def test_tag_inside_a_string_is_not_a_comment(self) -> None:
        """Reads comments only."""
        lines = K_PYTHON + ('K_WORD = "# TODO"',)

        self.assertEqual([], rules("src/mix.py", lines))
