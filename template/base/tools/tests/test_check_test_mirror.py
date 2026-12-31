# test_check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the test mirror check (conformance row C17)."""

from __future__ import annotations

import unittest

from tools.check_test_mirror import Mirror, orphan_tests

K_TEST_SIZE = "small"


class TestMirrorTest(unittest.TestCase):
    """Tests orphan_tests."""

    def test_test_without_its_unit_is_reported_in_each_layout(self) -> None:
        """Names a Python, a C++, a Rust and a TypeScript test and one of a tools module."""
        orphans = [
            "tests/audio/test_mix.py",
            "tests/core/clock/test_tick.cpp",
            "tests/core/clock/time/test_tick.rs",
            "tests/web/viewer.test.ts",
            "tools/tests/test_x.py",
        ]

        self.assertEqual(orphans, orphan_tests([*orphans, "source/acme/audio/other.py"]))

    def test_test_beside_its_unit_is_accepted_in_each_layout(self) -> None:
        """Accepts a test file and a test folder of each language's unit."""
        keys = [
            "source/acme/audio/mix.py",
            "tests/audio/test_mix.py",
            "include/Acme/audio/bus.hpp",
            "tests/audio/test_bus/test_routing.cpp",
            "modules/core/clock/source/time/tick.rs",
            "tests/core/clock/time/test_tick.rs",
            "modules/core/clock/source/clock/__main__.py",
            "tests/core/clock/test_main.py",
            "modules/core/clock/include/Acme/clock/tick.hpp",
            "tests/core/clock/test_tick.cpp",
            "tests/core/clock/compile_tick.cpp",
            "tools/x.py",
            "tools/tests/test_x.py",
        ]

        self.assertEqual([], orphan_tests(keys))

    def test_unit_without_a_test_is_accepted(self) -> None:
        """Leaves it to the testing skill which promises a test holds."""
        self.assertEqual([], orphan_tests(["source/acme/audio/mix.py", "tools/x.py"]))

    def test_folders_that_mirror_nothing_are_left_alone(self) -> None:
        """Skips test support, the package test and a Rust package's integration tests."""
        keys = [
            "tests/support/test_clock.py",
            "tests/package/test_install.py",
            "tests/integration/test_reads.rs",
        ]

        self.assertEqual([keys[2]], orphan_tests(keys))
        self.assertEqual([], orphan_tests([*keys, "src/lib.rs"]))

    def test_project_mirrors_replace_the_layout(self) -> None:
        """Uses the folders a `[[mirror]]` row sets."""
        keys = ["app/a.py", "checks/test_a.py", "checks/test_b.py", "tests/test_c.py"]

        self.assertEqual(["checks/test_b.py"], orphan_tests(keys, (Mirror("app", "checks"),)))
