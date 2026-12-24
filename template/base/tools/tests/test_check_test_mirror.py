# test_check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the test mirror check (conformance row C17)."""

from __future__ import annotations

import unittest

from tools.check_test_mirror import Mirror, missing_tests, only_declares

K_TEST_SIZE = "small"


class TestMirrorTest(unittest.TestCase):
    """Tests missing_tests and only_declares."""

    def test_unit_without_its_mirrored_test_is_reported(self) -> None:
        """Names the test path of a Python file, a header and a tools module."""
        keys = [
            "source/acme/audio/mix.py",
            "include/Acme/audio/mix.hpp",
            "tools/x.py",
            "tools/__init__.py",
        ]

        found = missing_tests(keys)

        self.assertEqual(
            [
                ("source/acme/audio/mix.py", "tests/audio/test_mix.py"),
                ("include/Acme/audio/mix.hpp", "tests/audio/test_mix.cpp"),
                ("tools/x.py", "tools/tests/test_x.py"),
            ],
            found,
        )

    def test_unit_with_its_test_file_or_folder_is_accepted(self) -> None:
        """Accepts a test file and a test folder in its place."""
        keys = [
            "source/acme/audio/mix.py",
            "tests/audio/test_mix.py",
            "include/Acme/audio/bus.hpp",
            "tests/audio/test_bus/test_routing.cpp",
        ]

        self.assertEqual([], missing_tests(keys))

    def test_module_units_are_mirrored_by_tier_and_module(self) -> None:
        """Places Rust, Python and public header tests under the module's test folder."""
        keys = [
            "modules/core/clock/source/time/tick.rs",
            "modules/core/clock/source/clock/__main__.py",
            "modules/core/clock/include/Acme/clock/tick.hpp",
        ]

        wanted = [path for _, path in missing_tests(keys)]

        self.assertEqual(
            [
                "tests/core/clock/time/test_tick.rs",
                "tests/core/clock/test_main.py",
                "tests/core/clock/test_tick.cpp",
            ],
            wanted,
        )

    def test_files_that_are_no_unit_need_no_test(self) -> None:
        """Skips entry files, private files, private headers and type declarations."""
        keys = [
            "source/lib.rs",
            "source/acme/_parts.py",
            "source/audio/detail.hpp",
            "source/audio/index.ts",
            "source/audio/types.d.ts",
        ]

        self.assertEqual([], missing_tests(keys))

    def test_project_mirrors_replace_the_layout(self) -> None:
        """Uses the folders a `[[mirror]]` row sets."""
        found = missing_tests(["app/a.py"], (Mirror("app", "checks"),))

        self.assertEqual([("app/a.py", "checks/test_a.py")], found)

    def test_file_of_declarations_alone_is_told_from_one_with_code(self) -> None:
        """Accepts mod and use lines, and refuses a function."""
        declares = ("//! Declares it.", "", "#[cfg(test)]", "pub mod tick;", "pub use tick::{", "    Tick,", "};")

        self.assertEqual(
            (True, False, False),
            (
                only_declares(declares),
                only_declares(("fn a() {}",)),
                only_declares(("mod a {", "    fn b() {}", "}")),
            ),
        )
