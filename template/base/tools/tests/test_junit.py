# test_junit.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading and writing JUnit XML."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.junit import CaseTime, read_junit, write_junit

K_TEST_SIZE = "medium"
K_CTEST = """<?xml version="1.0"?>
<testsuite>
  <testcase classname="Small_Gemm" name="AddsTwo" time="0.004"/>
  <testcase classname="Medium_Io" name="ReadsFile" time="1.5"/>
  <testcase classname="Mixer" name="Mixes" time="0.2"/>
</testsuite>
"""


class JunitTest(unittest.TestCase):
    """Tests read_junit and write_junit."""

    def test_size_comes_from_the_suite_prefix_or_the_default(self) -> None:
        """Sizes Small_ and Medium_ suites by name and the rest by the default."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.xml"
            path.write_text(K_CTEST, encoding="utf-8")

            cases = read_junit(path, "large")

        self.assertEqual(
            [
                CaseTime("Small_Gemm.AddsTwo", "small", 0.004),
                CaseTime("Medium_Io.ReadsFile", "medium", 1.5),
                CaseTime("Mixer.Mixes", "large", 0.2),
            ],
            cases,
        )

    def test_size_is_read_where_each_runner_writes_the_name(self) -> None:
        """Finds the prefix in a CTest name, in a Rust test's path and in a pytest property."""
        cases = (
            '<testcase classname="Medium_Io.Reads" name="Medium_Io.Reads" time="1"/>',
            '<testcase classname="acme::api" name="time::tests::medium_reads" time="1"/>',
            '<testcase classname="tests.test_a" name="test_b" time="1"><properties>'
            '<property name="size" value="medium"/></properties></testcase>',
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.xml"
            path.write_text(f"<testsuite>{''.join(cases)}</testsuite>", encoding="utf-8")

            cases_read = read_junit(path)

        self.assertEqual(["medium"] * 3, [case.size for case in cases_read])
        self.assertEqual("Medium_Io.Reads", cases_read[0].name)

    def test_written_run_reads_back_with_its_sizes(self) -> None:
        """Keeps each case's name, size and time through a file."""
        cases = [CaseTime("pkg.T.test_a", "small", 0.25), CaseTime("pkg.T.test_b", "medium", 2.0)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out" / "run.xml"
            write_junit(path, cases, ["pkg.T.test_b"])

            read = read_junit(path)

        self.assertEqual(cases, read)
