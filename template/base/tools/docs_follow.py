# docs_follow.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Finds the pages a commit leaves behind: a described file changed, its page not."""

from __future__ import annotations

import fnmatch
import re
import subprocess
from collections.abc import Collection, Mapping
from pathlib import Path

from tools.repository_files import is_under, list_files

K_DESCRIBES = "**Describes:**"
K_DESCRIBES_LINES = 12
K_CODE_SPAN = re.compile(r"`([^`]+)`")
K_DOCS_LINE = re.compile(r"^Docs: (\S+) unchanged \(\S.*\)$")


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
    excused = {
        match[1] for match in map(K_DOCS_LINE.match, message.splitlines()) if match is not None
    }
    return sorted(
        page
        for page, cited in descriptions.items()
        if page not in changed
        and page not in excused
        and any(_describes(path, key) for path in cited for key in changed)
    )


def staged_files(root: Path) -> list[str]:
    """Returns the paths the commit being made changes, empty outside a git repository."""
    command = ["git", "diff", "--cached", "--name-only", "-z"]
    done = subprocess.run(command, cwd=root, capture_output=True, check=False)
    if done.returncode != 0:
        return []
    return [key for key in done.stdout.decode("utf-8").split("\0") if key]


def _describes(cited: str, key: str) -> bool:
    """Returns whether a cited path, folder or glob covers a changed file."""
    if any(mark in cited for mark in "*?["):
        return fnmatch.fnmatch(key, cited)
    return is_under(key, cited)
