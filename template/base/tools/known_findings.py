# known_findings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Lets through the findings tools/known_findings.toml lists, and fails a list that grows."""

from __future__ import annotations

import re
import tomllib
from collections import Counter
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.commit_base import earlier_commits
from tools.finding import format_finding
from tools.git_runner import git
from tools.text_files import read_text

K_KNOWN = "tools/known_findings.toml"
K_LINE_NUMBER = re.compile(r"^([^:]+):\d+: ")


@dataclass(frozen=True, slots=True)
class Known:
    """Holds one listed finding, without its line number, its count and its open entry."""

    finding: str
    count: int
    backlog: str


def parse_known(text: str) -> list[Known]:
    """Returns the entries of a known findings file."""
    rows = tomllib.loads(text).get("finding", [])
    return [Known(row["finding"], int(row.get("count", 1)), row["backlog"]) for row in rows]


def without_line(finding: str) -> str:
    """Returns a finding with its line number taken out, so an edit above it does not move it."""
    return K_LINE_NUMBER.sub(r"\1: ", finding, count=1)


def apply_known(
    findings: Sequence[str],
    known: Sequence[Known],
    open_ids: Collection[str],
    previous: Sequence[Known] | None,
) -> list[str]:
    """Returns the findings the list does not allow and one for each list entry out of rule."""
    found = Counter(without_line(finding) for finding in findings)
    allowed = {entry.finding: entry for entry in known}
    left = [finding for finding in findings if without_line(finding) not in allowed]
    for entry in known:
        if found[entry.finding] == 0:
            left.append(_issue(f"no longer found, delete it: {entry.finding}"))
        elif found[entry.finding] < entry.count:
            count = found[entry.finding]
            left.append(_issue(f"found {count} times, lower its count: {entry.finding}"))
        elif found[entry.finding] > entry.count:
            count = found[entry.finding]
            left.append(_issue(f"found {count} times, over its count: {entry.finding}"))
        if entry.backlog not in open_ids:
            left.append(_issue(f"{entry.backlog} is not an open entry: {entry.finding}"))
    if previous is not None and _total(known) > _total(previous):
        grown = f"the list grew from {_total(previous)} to {_total(known)}; it only shrinks"
        left.append(_issue(grown))
    return left


def read_known(root: Path) -> list[Known]:
    """Returns the repository's list, empty when it has none."""
    path = root / K_KNOWN
    return parse_known(read_text(path)) if path.is_file() else []


def read_previous(git_root: Path) -> list[Known] | None:
    """Returns the shortest list the earlier commits hold, or None when none of them holds one."""
    texts = (git(git_root, "show", f"{commit}:./{K_KNOWN}") for commit in earlier_commits(git_root))
    return min((parse_known(text) for text in texts if text is not None), key=_total, default=None)


def _total(known: Sequence[Known]) -> int:
    """Returns how many findings a list allows."""
    return sum(entry.count for entry in known)


def _issue(message: str) -> str:
    """Formats one finding of the list."""
    return format_finding(K_KNOWN, 1, "rule_known_findings", message)
