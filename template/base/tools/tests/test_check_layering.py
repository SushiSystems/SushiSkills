# test_check_layering.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the layering check (conformance row C14)."""

from __future__ import annotations

import unittest

from tools.check_layering import Boundary, rule_boundary

K_TEST_SIZE = "small"
K_BOUNDARIES = (Boundary("source/core", ("acme.app", "Acme/app/", "acme_app")),)


class LayeringTest(unittest.TestCase):
    """Tests rule_boundary."""

    def test_forbidden_import_is_reported_in_each_language(self) -> None:
        """Reports a Python import, a C++ include and a Rust use across the boundary."""
        cases = (
            ("source/core/a.py", ("import os", "from acme.app.view import x")),
            ("source/core/a.cpp", ("#include <vector>", '#include "Acme/app/view.hpp"')),
            ("source/core/a.rs", ("use std::fmt;", "pub use acme_app::view::View;")),
        )
        for key, lines in cases:
            with self.subTest(key=key):
                found = list(rule_boundary(key, lines, K_BOUNDARIES))
                heads = [":".join(finding.split(":")[:3]) for finding in found]
                self.assertEqual([f"{key}:2: rule_boundary"], heads)

    def test_import_outside_the_bounded_folder_or_prefix_is_accepted(self) -> None:
        """Accepts the same import from another folder and a name that only starts alike."""
        cases = (
            ("source/app/a.py", "import acme.app"),
            ("source/core/a.py", "import acme.application"),
        )
        for key, line in cases:
            with self.subTest(key=key):
                self.assertEqual([], list(rule_boundary(key, (line,), K_BOUNDARIES)))
