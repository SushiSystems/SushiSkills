# test_check_layering.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the layering check (conformance row C14)."""

from __future__ import annotations

import unittest

from tools.check_layering import Boundary, package_of, rule_boundary
from tools.imports import read_imports

K_TEST_SIZE = "small"
K_BOUNDARIES = (Boundary("source/core", ("acme.app", "Acme/app/", "acme_app", "source/app")),)


def crossings(key: str, text: str, package: str = "") -> list[str]:
    """Returns where a file's text crosses a boundary, as `path:line: rule`."""
    found = rule_boundary(key, read_imports(key, text, package), K_BOUNDARIES)
    return [":".join(finding.split(":")[:3]) for finding in found]


class LayeringTest(unittest.TestCase):
    """Tests rule_boundary."""

    def test_forbidden_import_is_reported_in_each_language(self) -> None:
        """Reports a Python import, a C++ include and a Rust use across the boundary."""
        cases = (
            ("source/core/a.py", "import os\nfrom acme.app.view import x, y"),
            ("source/core/a.py", "import os\nfrom acme import app"),
            ("source/core/a.py", "x = 1\nimport os, acme.app"),
            ("source/core/a.cpp", '#include <vector>\n#include "Acme/app/view.hpp"'),
            ("source/core/a.cpp", '#include <vector>\n#include "../app/view.hpp"'),
            ("source/core/a.rs", "use std::fmt;\npub use acme_app::view::View;"),
            ("source/core/a.rs", "use std::fmt;\nuse {std::io, acme_app::{a, b::C}};"),
            ("source/core/a.ts", "import {\n  view } from '../app/view';"),
        )
        for key, text in cases:
            with self.subTest(text=text):
                self.assertEqual([f"{key}:2: rule_boundary"], crossings(key, text))

    def test_relative_python_import_starts_from_its_package(self) -> None:
        """Reports `..app` from the package the folders with `__init__.py` give."""
        keys = {"source/core/acme/__init__.py", "source/core/acme/low/__init__.py"}
        key = "source/core/acme/low/a.py"

        package = package_of(key, keys)

        self.assertEqual("acme.low", package)
        self.assertEqual([f"{key}:1: rule_boundary"], crossings(key, "from ..app import x", package))
        self.assertEqual([], crossings(key, "from .app import x", package))

    def test_import_outside_the_bounded_folder_or_prefix_is_accepted(self) -> None:
        """Accepts the same import from another folder and a name that only starts alike."""
        cases = (
            ("source/app/a.py", "import acme.app"),
            ("source/core/a.py", "import acme.application"),
            ("source/core/a.cpp", '/* #include "Acme/app/view.hpp" */'),
        )
        for key, text in cases:
            with self.subTest(key=key):
                self.assertEqual([], crossings(key, text))
