# check_test_mirror.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each mirrored test file has its source unit; a unit without a test is no finding."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import is_under, list_files, normal_path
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
#: The test folders of the repository-layout skill, each with the folders in it that mirror nothing.
K_TEST_FOLDERS = {"tests": ("package", "support"), "tools/tests": (), "cli/tests": ()}
#: What a test folder of a Rust package at the root also holds: the tests that see it from outside.
K_INTEGRATION = "tests/integration"
K_RUST_ROOTS = ("src/lib.rs", "src/main.rs")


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
        Mirror(normal_path(row["source"]), normal_path(row["tests"]), int(row.get("strip", 0)))
        for row in read_list(root, "mirror")
    )


def orphan_tests(keys: Sequence[str], mirrors: Sequence[Mirror] = ()) -> list[str]:
    """Returns each test file that is named for a unit the source does not hold.

    A unit's test is one file, or a folder `test_<unit>/` of files.
    """
    units = set(_unit_tests(keys, mirrors))
    folders = _test_folders(keys, mirrors)
    return [
        key
        for key in keys
        if _is_test(key)
        and any(is_under(key, folder) for folder in folders)
        and not any(is_under(key, apart) for folder in folders for apart in folders[folder])
        and key not in units
        and not any(parent in units for parent in _parents(key))
    ]


def check_test_mirror(root: Path) -> list[str]:
    """Returns a finding for each mirrored test file without its source unit."""
    message = "mirrors no source file; rename it or move it to its unit's mirror"
    return [
        format_finding(key, 1, "rule_orphan_test", message)
        for key in orphan_tests(list_files(root, tuple(K_TEST_NAMES) + (".cpp",)), read_mirrors(root))
    ]


def _unit_tests(keys: Sequence[str], mirrors: Sequence[Mirror]) -> Iterator[str]:
    """Yields the test file and the test folder of each source unit."""
    for key in keys:
        name = key.rsplit("/", 1)[-1]
        stem, dot, extension = name.rpartition(".")
        folder = None if _holds_no_unit(name) else _folder_of(key, mirrors)
        if dot + extension not in K_TEST_NAMES or folder is None:
            continue
        stem = "main" if name == "__main__.py" else stem
        yield f"{folder}/{K_TEST_NAMES[dot + extension].format(stem)}"
        yield f"{folder}/test_{stem}"


def _test_folders(keys: Sequence[str], mirrors: Sequence[Mirror]) -> dict[str, tuple[str, ...]]:
    """Returns the folders whose tests are judged, each with the folders in it that mirror nothing."""
    names = [mirror.tests for mirror in mirrors] if mirrors else list(K_TEST_FOLDERS)
    apart = {name: tuple(f"{name}/{inner}" for inner in K_TEST_FOLDERS.get(name, ())) for name in names}
    if "tests" in apart and any(root in keys for root in K_RUST_ROOTS):
        apart["tests"] += (K_INTEGRATION,)
    return apart


def _is_test(key: str) -> bool:
    """Returns whether a file is named as the test of a unit; a `compile_` check is none."""
    name = key.rsplit("/", 1)[-1]
    return name.startswith("test_") or ".test." in name


def _parents(key: str) -> Iterator[str]:
    """Yields each folder above a path."""
    while "/" in key:
        key = key.rsplit("/", 1)[0]
        yield key


def _folder_of(key: str, mirrors: Sequence[Mirror]) -> str | None:
    """Returns a unit's test folder from the project's mirrors, or else from the layout."""
    if not mirrors:
        return layout_folder(key)
    found = (mirror.test_folder(key) for mirror in mirrors)
    return next((folder for folder in found if folder is not None), None)


def _holds_no_unit(name: str) -> bool:
    """Returns whether a file is a marker, an entry, a private file, a declaration or a test."""
    private = name.startswith("_") and name != "__main__.py"
    return name in K_NOT_UNITS or name.endswith(".d.ts") or private or _is_test(name)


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
