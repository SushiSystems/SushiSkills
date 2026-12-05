# test_conformance.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the conformance map against the standard's list and the C++ tolerance helper (C18)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tools.conformance import K_ROWS, find_conformance, listed_rows

K_TEST_SIZE = "small"
K_TOOLS = Path(__file__).resolve().parents[1]
#: The helper where a project copied it, then where the template keeps it.
K_HELPERS = (
    K_TOOLS.parent / "tests" / "support" / "tolerance.hpp",
    K_TOOLS.parents[1] / "languages" / "cpp" / "files" / "tests" / "support" / "tolerance.hpp",
)
K_HELPER = next((path for path in K_HELPERS if path.is_file()), None)
K_LIST = find_conformance(K_TOOLS)
K_DERIVED = ("unit_roundoff", "measure_error", "measure_sum_of_products", "measure_operations")


class ConformanceTest(unittest.TestCase):
    """Tests K_ROWS and the tolerance helper."""

    @unittest.skipIf(K_LIST is None, "no skills/project-tools/references/conformance.md above")
    def test_every_listed_row_is_named_and_no_other(self) -> None:
        """Names what fills each row of the conformance list, in its order."""
        text = Path(str(K_LIST)).read_text(encoding="utf-8")

        self.assertEqual(listed_rows(text), list(K_ROWS))

    @unittest.skipIf(K_HELPER is None, "the repository compares no floating-point results in C++")
    def test_tolerance_helper_derives_every_bound_and_types_no_epsilon(self) -> None:
        """Declares the derived bounds and no hand-typed tolerance such as 1e-6."""
        text = Path(str(K_HELPER)).read_text(encoding="utf-8")

        self.assertEqual([], [name for name in K_DERIVED if f"{name}(" not in text])
        self.assertIsNone(re.search(r"\b\d+(\.\d+)?e-\d+", text))
