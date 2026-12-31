# junit.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads and writes the JUnit XML that test runners leave, as one time per test case."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ElementTree
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

K_SIZES = ("small", "medium", "large")
K_SIZE_PREFIX = re.compile(r"^(small|medium|large)[_.]", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class CaseTime:
    """Holds one test case: its full name, its size and the seconds it took."""

    name: str
    size: str
    seconds: float


def read_junit(path: Path, default_size: str = "") -> list[CaseTime]:
    """Returns the cases of a JUnit file, each sized by its property, its name or the default."""
    cases = []
    for case in ElementTree.parse(path).getroot().iter("testcase"):
        classname, name = case.get("classname", ""), case.get("name", "")
        # CTest writes the whole name in both places.
        full = f"{classname}.{name}" if classname not in ("", name) else name
        size = _size(case, classname, name, default_size)
        cases.append(CaseTime(full, size, float(case.get("time", 0))))
    return cases


def write_junit(path: Path, cases: Sequence[CaseTime], failed: Sequence[str]) -> None:
    """Writes the cases as one suite, each with its size as a property."""
    suite = ElementTree.Element(
        "testsuite",
        name="tests",
        tests=str(len(cases)),
        failures=str(len(failed)),
        time=f"{sum(case.seconds for case in cases):.6f}",
    )
    for case in cases:
        classname, _, name = case.name.rpartition(".")
        element = ElementTree.SubElement(
            suite, "testcase", classname=classname, name=name, time=f"{case.seconds:.6f}"
        )
        properties = ElementTree.SubElement(element, "properties")
        ElementTree.SubElement(properties, "property", name="size", value=case.size)
        if case.name in failed:
            ElementTree.SubElement(element, "failure", message="failed")
    path.parent.mkdir(parents=True, exist_ok=True)
    ElementTree.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


def _size(case: ElementTree.Element, classname: str, name: str, default_size: str) -> str:
    """Returns a case's size from its `size` property, a size prefix or the default.

    The prefix opens the suite's name, in the class name or before the case's, or the last part of
    a Rust test's path.
    """
    for prop in case.iter("property"):
        if prop.get("name") == "size" and prop.get("value") in K_SIZES:
            return str(prop.get("value"))
    for word in (classname.rsplit(".", 1)[-1], name, name.rsplit("::", 1)[-1]):
        match = K_SIZE_PREFIX.match(word + ".")
        if match:
            return match[1].lower()
    return default_size
