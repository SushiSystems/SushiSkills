# test_check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the test mirror check (conformance row C17)."""

from __future__ import annotations

import unittest

from tools.check_test_mirror import K_DEFAULT_MIRRORS, missing_tests

K_TEST_SIZE = "small"


class TestMirrorTest(unittest.TestCase):
    """Tests missing_tests with the default mirrors."""

    def test_unit_without_its_mirrored_test_is_reported(self) -> None:
        """Names the test path of a Python file, a header and a tools module."""
        keys = [
            "source/acme/audio/mix.py",
            "include/Acme/audio/mix.hpp",
            "tools/x.py",
            "tools/__init__.py",
        ]

        found = missing_tests(keys, K_DEFAULT_MIRRORS)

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

        self.assertEqual([], missing_tests(keys, K_DEFAULT_MIRRORS))
