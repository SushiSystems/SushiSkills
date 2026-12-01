# check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each source unit has its mirrored test file."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.settings import read_list

#: Files that hold no unit of their own: package markers, entry points and test setup.
K_NOT_UNITS = frozenset({"__init__.py", "__main__.py", "conftest.py"})
K_TEST_NAMES = {
    ".py": "test_{}.py",
    ".hpp": "test_{}.cpp",
    ".h": "test_{}.cpp",
    ".ts": "{}.test.ts",
}


@dataclass(frozen=True, slots=True)
class Mirror:
    """Holds one `[[mirror]]` row: a source folder, its test folder and the folders to drop."""

    source: str
    tests: str
    strip: int = 0

    def test_path(self, key: str) -> str:
        """Returns where the test of a unit under the source folder lives, without its suffix."""
        inner = key[len(self.source) + 1 :].split("/")
        folders = inner[self.strip : -1]
        return "/".join([self.tests, *folders])


#: The mirrors of the repository-layout skill; a project sets its own with `[[mirror]]`.
K_DEFAULT_MIRRORS = (
    Mirror("tools", "tools/tests"),
    Mirror("source", "tests", 1),
    Mirror("include", "tests", 1),
)


def read_mirrors(root: Path) -> tuple[Mirror, ...]:
    """Returns the mirrors the settings set, or the defaults."""
    rows = read_list(root, "mirror")
    if not rows:
        return K_DEFAULT_MIRRORS
    return tuple(Mirror(row["source"], row["tests"], int(row.get("strip", 0))) for row in rows)


def missing_tests(keys: Sequence[str], mirrors: Sequence[Mirror]) -> list[tuple[str, str]]:
    """Returns each unit without its test file or folder, with the test path it needs."""
    present = set(keys)
    folders = {key.rsplit("/", 1)[0] for key in keys if "/" in key}
    missing = []
    for key in keys:
        mirror = next((m for m in mirrors if is_under(key, m.source) and key != m.source), None)
        name = key.rsplit("/", 1)[-1]
        suffix = "." + name.rsplit(".", 1)[-1] if "." in name else ""
        if mirror is None or suffix not in K_TEST_NAMES or name in K_NOT_UNITS:
            continue
        if is_under(key, mirror.tests) or name.endswith(".test.ts") or name.startswith("test_"):
            continue
        stem = name[: -len(suffix)]
        wanted = f"{mirror.test_path(key)}/{K_TEST_NAMES[suffix].format(stem)}"
        folder = f"{mirror.test_path(key)}/test_{stem}"
        if wanted not in present and folder not in folders:
            missing.append((key, wanted))
    return missing


def check_test_mirror(root: Path) -> list[str]:
    """Returns a finding for each source unit without its mirrored test."""
    keys = list_files(root, tuple(K_TEST_NAMES))
    return [
        format_finding(key, 1, "rule_test_mirror", f"has no test {wanted}")
        for key, wanted in missing_tests(keys, read_mirrors(root))
    ]
