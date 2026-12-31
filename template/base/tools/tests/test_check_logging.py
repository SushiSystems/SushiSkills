# test_check_logging.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the logging check (conformance row C19)."""

from __future__ import annotations

import unittest

from tools.check_logging import rule_direct_output

K_TEST_SIZE = "small"


class LoggingTest(unittest.TestCase):
    """Tests rule_direct_output."""

    def test_output_around_the_logger_is_reported_in_each_language(self) -> None:
        """Reports the line that writes, and neither a comment nor a string that names the call."""
        cases = (
            ("src/a.py", "K_LOGGER.info('print(1)')\nprint('x')"),
            ("src/a.py", "import sys\nif True: sys.stdout.write('x')"),
            ("src/a.cpp", "// std::cout in a comment\nstd::cout << x;"),
            ("src/a.cpp", 'log("std::cout");\nstd::printf("x");'),
            ("src/a.ts", "logger.info(x);\nconsole.log(x);"),
            ("src/a.rs", 'tracing::info!("x");\nprintln!("x");'),
        )
        for key, text in cases:
            with self.subTest(key=key, text=text):
                found = list(rule_direct_output(key, text))
                self.assertEqual([f"{key}:2"], [":".join(f.split(":")[:2]) for f in found])
