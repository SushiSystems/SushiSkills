# check_reminder.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that the doctrine reminder the hooks print is the text of the skills it was written from.

Usage: python tools/skills/check_reminder.py [repository root] [--report] [--rule NAME]
"""

from __future__ import annotations

import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

K_HOOKS = Path(__file__).resolve().parents[2] / "claude" / "hooks"
sys.path.insert(0, str(K_HOOKS))

import remind_doctrine  # noqa: E402
from sushicore.tools.checking.checker import Checker, Issue, run  # noqa: E402


@dataclass(frozen=True, slots=True)
class Reminder:
    """Holds one reminder file, the text it has to hold and the text it holds."""

    path: Path
    wanted: str
    held: str


def rule_current(reminder: Reminder) -> Iterator[Issue]:
    """Yields an issue for a reminder file that differs from what the skills give."""
    if reminder.held != reminder.wanted:
        yield Issue(reminder.path, 1, "is stale; run: python claude/hooks/remind_doctrine.py write")


def rule_length(reminder: Reminder) -> Iterator[Issue]:
    """Yields an issue for a reminder a harness would cut to a preview."""
    limit = remind_doctrine.K_SESSION_BUDGET
    if len(reminder.wanted) > limit:
        yield Issue(reminder.path, 1, f"{len(reminder.wanted)} characters, the limit is {limit}")


def collect(paths: list[Path]) -> Iterable[Reminder]:
    """Returns the reminder files of this checkout, whatever the paths, since each is written from it."""
    return [
        Reminder(path, wanted, path.read_text(encoding="utf-8") if path.is_file() else "")
        for path, wanted in remind_doctrine.expected_files().items()
    ]


K_CHECKER = Checker(
    description="Checks that the doctrine reminder follows the skills.",
    collect=collect,
    rules={"rule_current": rule_current, "rule_length": rule_length},
)

if __name__ == "__main__":
    sys.exit(run(K_CHECKER))
