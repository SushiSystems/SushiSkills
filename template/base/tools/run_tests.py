# run_tests.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs unittest tests by size, ending a hung case at its size's timeout, and judges the times."""

from __future__ import annotations

import argparse
import faulthandler
import sys
import time
import unittest
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, TextIO, cast

from tools.budget import K_EXEMPTIONS, K_TIMEOUTS, judge_cases
from tools.junit import K_SIZES, CaseTime, write_junit

K_SIZE_NAME = "K_TEST_SIZE"
K_DEFAULT_SIZES = ("small", "medium")
K_LOADER_MODULE = "unittest.loader"
#: The timeout of what runs between two cases: an import, a class or module fixture.
K_OUTSIDE_TIMEOUT = max(K_TIMEOUTS.values())


class TimedResult(unittest.TextTestResult):
    """Records each case's time and ends the process when a case outlives its timeout."""

    def __init__(self, *arguments: Any, timeouts: Mapping[str, float], **options: Any) -> None:
        """Creates the result with the timeout of each size."""
        super().__init__(*arguments, **options)
        self.timeouts = timeouts
        self.times: list[CaseTime] = []
        self._started = 0.0

    def startTest(self, test: unittest.TestCase) -> None:  # noqa: N802
        """Arms the timeout of the case's size and starts its clock."""
        super().startTest(test)
        limit = self.timeouts.get(size_of(test), max(self.timeouts.values()))
        faulthandler.dump_traceback_later(limit, exit=True)
        self._started = time.perf_counter()

    def stopTest(self, test: unittest.TestCase) -> None:  # noqa: N802
        """Arms the timeout of what runs before the next case and records the case's time."""
        seconds = time.perf_counter() - self._started
        faulthandler.dump_traceback_later(K_OUTSIDE_TIMEOUT, exit=True)
        if size_of(test):
            self.times.append(CaseTime(test.id(), size_of(test), seconds))
        super().stopTest(test)


def size_of(test: unittest.TestCase) -> str:
    """Returns the size the test's module declares in K_TEST_SIZE, empty when it declares none."""
    size = getattr(sys.modules.get(type(test).__module__), K_SIZE_NAME, "")
    return size if size in K_SIZES else ""


def select_cases(
    suite: unittest.TestSuite, sizes: Sequence[str]
) -> tuple[unittest.TestSuite, list[str]]:
    """Returns the cases of the chosen sizes, and the name of each case that declares no size."""
    chosen, unsized = unittest.TestSuite(), []
    for case in _cases(suite):
        size = size_of(case)
        if type(case).__module__ == K_LOADER_MODULE:
            # A module that failed to import runs as a case that reports the error.
            chosen.addTest(case)
        elif not size:
            unsized.append(case.id())
        elif size in sizes:
            chosen.addTest(case)
    return chosen, unsized


def run_suite(
    suite: unittest.TestSuite, timeouts: Mapping[str, float], stream: TextIO
) -> TimedResult:
    """Runs the cases one after another, prints their failures, and returns the result."""

    def make_result(*arguments: Any, **options: Any) -> TimedResult:
        """Returns a result that knows the timeouts."""
        return TimedResult(*arguments, timeouts=timeouts, **options)

    runner = unittest.TextTestRunner(stream, verbosity=0, resultclass=make_result)
    return cast(TimedResult, runner.run(suite))


def main(root: Path, arguments: list[str]) -> int:
    """Runs a folder's tests of the chosen sizes and returns 1 on a failure or a budget finding."""
    parser = argparse.ArgumentParser(prog="python -m tools run-tests")
    parser.add_argument("folder", type=Path, help="the folder whose test_*.py files run")
    parser.add_argument("--size", action="append", choices=(*K_SIZES, "all"), default=[])
    parser.add_argument("--junit", type=Path, help="where to write the JUnit XML of the run")
    options = parser.parse_args(arguments)
    sizes = K_SIZES if "all" in options.size else tuple(options.size) or K_DEFAULT_SIZES
    folder = (root / options.folder).resolve()
    top = root.resolve() if folder.is_relative_to(root.resolve()) else folder
    faulthandler.dump_traceback_later(K_OUTSIDE_TIMEOUT, exit=True)
    try:
        found = unittest.defaultTestLoader.discover(str(folder), top_level_dir=str(top))
        suite, unsized = select_cases(found, sizes)
        result = run_suite(suite, K_TIMEOUTS, sys.stderr)
    finally:
        faulthandler.cancel_dump_traceback_later()
    failed = [test.id() for test, _ in (*result.failures, *result.errors)]
    if options.junit:
        write_junit(options.junit, result.times, failed)
    findings = [f"{name}: declares no {K_SIZE_NAME}" for name in unsized]
    if not suite.countTestCases():
        findings.append(f"{options.folder.as_posix()}: no case of size {', '.join(sizes)} ran")
    findings += judge_cases(root, options.folder.as_posix(), result.times, root / K_EXEMPTIONS)
    for finding in findings:
        print(finding)
    return 1 if findings or not result.wasSuccessful() else 0


def _cases(suite: unittest.TestSuite) -> Iterator[unittest.TestCase]:
    """Yields every case of a nested suite."""
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _cases(item)
        else:
            yield item
