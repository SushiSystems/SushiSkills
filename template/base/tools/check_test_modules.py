# check_test_modules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that every Rust test file is a module of a test binary, so that it runs."""

from __future__ import annotations

import posixpath
import re
from collections.abc import Iterator
from pathlib import Path

from tools.cargo_workspace import Package, read_packages
from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.text_files import read_text

K_TESTS = "tests"
K_ROOT = "main.rs"
K_DIRECTORY_MODULE = "mod.rs"
#: A module kept in its own file, with the `#[path]` that may stand before it.
K_MODULE = re.compile(
    r'^\s*(?:#\[path\s*=\s*"(?P<path>[^"]+)"\]\s*)?'
    r"(?:pub(?:\([^)]*\))?\s+)?mod\s+(?P<name>\w+)\s*;",
    re.MULTILINE,
)
K_LINE_COMMENT = re.compile(r"^\s*//.*$", re.MULTILINE)


def check_test_modules(root: Path) -> list[str]:
    """Returns a finding for each Rust file under a test folder that no test binary reaches."""
    packages = read_packages(root)
    if not packages:
        return []
    present = set(list_files(root, (".rs",)))
    reached: set[str] = set()
    for package in packages:
        for key in _test_roots(package, present):
            _walk(root, key, present, reached, owns_folder=True)
    folders = {K_TESTS, *(_test_folder(package) for package in packages)}
    message = "no test binary declares this file, so none of it runs"
    return [
        format_finding(key, 1, "rule_test_declared", message)
        for key in sorted(present - reached)
        if any(is_under(key, folder) for folder in folders)
    ]


def _test_roots(package: Package, present: set[str]) -> Iterator[str]:
    """Yields the file of each test target a package declares or Cargo finds by itself."""
    for target in package.table.get("test", []):
        name = target.get("name", "")
        found = [f"{K_TESTS}/{name}.rs", f"{K_TESTS}/{name}/{K_ROOT}"]
        for written in [target["path"]] if "path" in target else found:
            key = posixpath.normpath(posixpath.join(package.folder, written))
            if key in present:
                yield key
    if package.table.get("package", {}).get("autotests", True):
        yield from (key for key in sorted(present) if _is_found(key, _test_folder(package)))


def _test_folder(package: Package) -> str:
    """Returns the folder Cargo takes a package's test targets from."""
    return posixpath.normpath(posixpath.join(package.folder, K_TESTS))


def _is_found(key: str, folder: str) -> bool:
    """Returns whether Cargo takes a file as a test target without being told."""
    parent, name = posixpath.split(key)
    return parent == folder or (name == K_ROOT and posixpath.dirname(parent) == folder)


def _walk(root: Path, key: str, present: set[str], reached: set[str], owns_folder: bool) -> None:
    """Adds a file and every module file it declares, however deep, to `reached`."""
    if key in reached:
        return
    reached.add(key)
    text = K_LINE_COMMENT.sub("", read_text(root / key))
    for declared, owns in _declared(key, text, present, owns_folder):
        _walk(root, declared, present, reached, owns)


def _declared(
    key: str, text: str, present: set[str], owns_folder: bool
) -> Iterator[tuple[str, bool]]:
    """Yields the file of each `mod` statement as the compiler resolves it.

    A crate root, a `mod.rs` and a `#[path]` file own their folder, marked True; another file
    owns the folder of its name.
    """
    folder = posixpath.dirname(key)
    own = folder if owns_folder else key.removesuffix(".rs")
    for found in K_MODULE.finditer(text):
        written = found["path"]
        if written:
            candidates = [(posixpath.join(folder, written), True)]
        else:
            module = found["name"]
            candidates = [
                (posixpath.join(own, f"{module}.rs"), False),
                (posixpath.join(own, module, K_DIRECTORY_MODULE), True),
            ]
        for candidate, owns in candidates:
            path = posixpath.normpath(candidate)
            if path in present:
                yield path, owns
                break
