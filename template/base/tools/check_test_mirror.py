# check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each source unit has its mirrored test file."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.settings import read_list

#: Files that hold no unit of their own, by name.
K_NOT_UNITS = frozenset({"__init__.py", "conftest.py", "index.ts", "lib.rs", "main.rs", "build.rs"})
K_TEST_NAMES = {
    ".py": "test_{}.py",
    ".rs": "test_{}.rs",
    ".hpp": "test_{}.cpp",
    ".h": "test_{}.cpp",
    ".ts": "{}.test.ts",
    ".tsx": "{}.test.tsx",
}
K_LINE_COMMENT = re.compile(r"//.*")
K_ATTRIBUTE = re.compile(r"#!?\[[^\]]*\]")
#: A Rust statement that declares or re-exports a module.
K_DECLARATION = re.compile(r"^(pub(\([^)]*\))?\s+)?(mod\s+\w+|use\s[\s\S]*)$")


@dataclass(frozen=True, slots=True)
class Mirror:
    """Holds one `[[mirror]]` row: a source folder, its test folder and the folders to drop."""

    source: str
    tests: str
    strip: int = 0

    def test_folder(self, key: str) -> str | None:
        """Returns the test folder of a unit under the source folder, or None outside it."""
        if not is_under(key, self.source) or is_under(key, self.tests) or key == self.source:
            return None
        inner = key[len(self.source) + 1 :].split("/")
        return "/".join([self.tests, *inner[self.strip : -1]])


def layout_folder(key: str) -> str | None:
    """Returns the test folder the repository-layout skill gives a unit, or None for no unit."""
    parts = key.split("/")
    if "tests" in parts[:-1]:
        return None
    if parts[0] in ("tools", "cli") and len(parts) > 1:
        return "/".join([parts[0], "tests", *parts[1:-1]])
    if parts[0] == "modules" and len(parts) > 3:
        return _source_folder(["tests", parts[1], parts[2]], parts[3:], parts[1:3])
    if parts[0] == "applications" and len(parts) > 2:
        base = ["tests", "applications", parts[1]]
        return _source_folder(base, parts[2:], ()) or "/".join([*base, *parts[2:-1]])
    return _source_folder(["tests"], parts, ())


def read_mirrors(root: Path) -> tuple[Mirror, ...]:
    """Returns the mirrors the settings set, none when the skill's layout holds."""
    return tuple(
        Mirror(row["source"], row["tests"], int(row.get("strip", 0)))
        for row in read_list(root, "mirror")
    )


def missing_tests(keys: Sequence[str], mirrors: Sequence[Mirror] = ()) -> list[tuple[str, str]]:
    """Returns each unit without its test file or folder, with the test path it needs."""
    present = set(keys)
    folders = {key.rsplit("/", 1)[0] for key in keys if "/" in key}
    missing = []
    for key in keys:
        name = key.rsplit("/", 1)[-1]
        stem, dot, extension = name.rpartition(".")
        suffix = dot + extension
        if suffix not in K_TEST_NAMES or _holds_no_unit(name):
            continue
        folder = _folder_of(key, mirrors)
        if folder is None:
            continue
        stem = "main" if name == "__main__.py" else stem
        wanted = f"{folder}/{K_TEST_NAMES[suffix].format(stem)}"
        if wanted not in present and f"{folder}/test_{stem}" not in folders:
            missing.append((key, wanted))
    return missing


def only_declares(lines: Sequence[str]) -> bool:
    """Returns whether a Rust file only declares and re-exports modules."""
    code = "\n".join(K_LINE_COMMENT.sub("", line) for line in lines)
    statements = (part.strip() for part in K_ATTRIBUTE.sub("", code).split(";"))
    return all(not statement or K_DECLARATION.match(statement) for statement in statements)


def check_test_mirror(root: Path) -> list[str]:
    """Returns a finding for each source unit without its mirrored test."""
    keys = list_files(root, tuple(K_TEST_NAMES))
    return [
        format_finding(key, 1, "rule_test_mirror", f"has no test {wanted}")
        for key, wanted in missing_tests(keys, read_mirrors(root))
        if not key.endswith(".rs")
        or not only_declares((root / key).read_text(encoding="utf-8").splitlines())
    ]


def _folder_of(key: str, mirrors: Sequence[Mirror]) -> str | None:
    """Returns a unit's test folder from the project's mirrors, or else from the layout."""
    if not mirrors:
        return layout_folder(key)
    found = (mirror.test_folder(key) for mirror in mirrors)
    return next((folder for folder in found if folder is not None), None)


def _holds_no_unit(name: str) -> bool:
    """Returns whether a file is a marker, an entry, a private file, a declaration or a test."""
    private = name.startswith("_") and name != "__main__.py"
    test = name.startswith("test_") or ".test." in name
    return name in K_NOT_UNITS or name.endswith(".d.ts") or private or test


def _source_folder(base: list[str], parts: list[str], owner: Sequence[str]) -> str | None:
    """Returns the test folder of a path under `source/` or `include/`, or None without a unit.

    Args:
        base: The owner's test folder.
        parts: The path inside the owner, from `source` or `include` on.
        owner: The tier and module names an include path repeats.
    """
    name = parts[-1]
    if parts[0] == "source":
        if name.endswith((".hpp", ".h")):
            return None
        inner = parts[2:-1] if name.endswith(".py") else parts[1:-1]
    elif parts[0] == "include":
        inner = parts[2:-1]
        for repeated in owner:
            if inner[:1] == [repeated]:
                inner = inner[1:]
    else:
        return None
    return "/".join([*base, *inner])
