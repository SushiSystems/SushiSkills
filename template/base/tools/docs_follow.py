# docs_follow.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Finds the pages a commit leaves behind: a described file or folder entry changed, not them."""

from __future__ import annotations

import fnmatch
import re
import subprocess
from collections.abc import Collection, Iterable, Mapping
from pathlib import Path

from tools.repository_files import is_under, list_files

K_DESCRIBES = "**Describes:**"
K_DESCRIBES_LINES = 12
K_README = "README.md"
K_CODE_SPAN = re.compile(r"`([^`]+)`")
K_DOCS_LINE = re.compile(r"^Docs: `?([^\s`]+)`? unchanged \(\S.*\)$")
K_DOCS_NONE = re.compile(r"^Docs: none \(\S.*\)$")
#: Pages with their own rules, which follow no change (the `documentation` skill).
K_NOT_FOLLOWED = ("docs/agent", "docs/design", "docs/backlog", "docs/BACKLOG.md", "docs/archive")


def read_descriptions(root: Path) -> dict[str, tuple[str, ...]]:
    """Returns each page with a Describes line and the paths that line cites."""
    descriptions: dict[str, tuple[str, ...]] = {}
    for key in list_files(root, (".md",)):
        head = (root / key).read_text(encoding="utf-8").splitlines()[:K_DESCRIBES_LINES]
        cited = tuple(
            path.strip().rstrip("/")
            for line in head
            if line.startswith(K_DESCRIBES)
            for path in K_CODE_SPAN.findall(line)
        )
        if cited:
            descriptions[key] = cited
    return descriptions


def pages_left_behind(
    descriptions: Mapping[str, tuple[str, ...]], changed: Collection[str], message: str
) -> list[str]:
    """Returns the pages whose described file changed while the page and a Docs line did not."""
    stale = (
        page
        for page, cited in descriptions.items()
        if any(_describes(path, key) for path in cited for key in changed)
    )
    return _unexcused(stale, changed, message)


def readmes_left_behind(
    before: Collection[str], after: Collection[str], changed: Collection[str], message: str
) -> list[str]:
    """Returns the READMEs whose folder gained or lost a whole entry while they did not change.

    Args:
        before: The files of the last commit.
        after: The files of the commit being made.
    """
    readmes = (path for path in after if path == K_README or path.endswith("/" + K_README))
    stale = (
        page
        for page in readmes
        if _entries(page, before) ^ _entries(page, after)
    )
    return _unexcused(stale, changed, message)


def staged_files(root: Path) -> list[str]:
    """Returns the paths the commit being made changes, empty outside a git repository."""
    command = ["git", "diff", "--cached", "--name-only", "-z"]
    done = subprocess.run(command, cwd=root, capture_output=True, check=False)
    if done.returncode != 0:
        return []
    return [key for key in done.stdout.decode("utf-8").split("\0") if key]


def tree_files(root: Path, commit: str = "") -> list[str]:
    """Returns the files of a commit, or of the index, empty when git has none."""
    listing = ["ls-tree", "-r", "--name-only", commit] if commit else ["ls-files"]
    command = ["git", *listing, "-z"]
    done = subprocess.run(command, cwd=root, capture_output=True, check=False)
    if done.returncode != 0:
        return []
    return [key for key in done.stdout.decode("utf-8").split("\0") if key]


def _unexcused(pages: Iterable[str], changed: Collection[str], message: str) -> list[str]:
    """Returns the followed pages that neither the commit nor a Docs line accounts for."""
    lines = message.splitlines()
    if any(K_DOCS_NONE.match(line) for line in lines):
        return []
    excused = {match[1] for match in map(K_DOCS_LINE.match, lines) if match is not None}
    return sorted(
        page
        for page in pages
        if page not in changed
        and page not in excused
        and not any(is_under(page, folder) for folder in K_NOT_FOLLOWED)
    )


def _entries(readme: str, files: Collection[str]) -> set[str]:
    """Returns the entries of a README's folder that hold a followed file."""
    prefix = readme[: -len(K_README)]
    return {
        key[len(prefix) :].split("/", 1)[0]
        for key in files
        if key.startswith(prefix)
        and key != readme
        and not any(is_under(key, folder) for folder in K_NOT_FOLLOWED)
    }


def _describes(cited: str, key: str) -> bool:
    """Returns whether a cited path, folder or glob covers a changed file."""
    if any(mark in cited for mark in "*?["):
        return fnmatch.fnmatch(key, cited)
    return is_under(key, cited)
