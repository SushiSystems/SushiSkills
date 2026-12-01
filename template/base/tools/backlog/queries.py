# queries.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Answers the read questions of the backlog: next, list and here."""

from __future__ import annotations

import datetime
import re
from collections.abc import Sequence
from dataclasses import dataclass

from tools.backlog.entry import K_AGE_LIMITS, BacklogError, Entry

K_READY_STATES = ("open", "unmeasured")
K_PRIORITY_RANGE = re.compile(r"^(P[0-3])(?:\.\.(P[0-3]))?$")
K_SOURCE_PATH = re.compile(r"`([^`]+)`|^([^\s`]+)")


@dataclass(frozen=True, slots=True)
class EntryFilter:
    """Holds the filters of `backlog list`; an empty field filters nothing."""

    state: str = ""
    priorities: str = ""
    late_only: bool = False


def next_entries(entries: Sequence[Entry], count: int) -> list[Entry]:
    """Returns the ready entries an agent takes, by priority, then age, then number."""
    ready = [e for e in entries if e.state in K_READY_STATES and not e.blocked_by]
    return sorted(ready, key=lambda e: (e.priority, e.opened, e.number))[:count]


def filter_entries(
    entries: Sequence[Entry], wanted: EntryFilter, today: datetime.date
) -> list[Entry]:
    """Returns the entries that pass every filter, by number.

    Raises:
        BacklogError: the priority filter is neither `Pn` nor `Pn..Pm`.
    """
    priorities = _priorities(wanted.priorities)
    return sorted(
        (
            entry
            for entry in entries
            if (not wanted.state or entry.state == wanted.state)
            and entry.priority in priorities
            and (not wanted.late_only or entry.is_late(today))
        ),
        key=lambda entry: entry.number,
    )


def entries_on(entries: Sequence[Entry], path: str) -> list[Entry]:
    """Returns the entries whose Source is the path, a folder holding it or a file inside it."""
    wanted = path.strip().strip("/").replace("\\", "/")
    return [entry for entry in entries if _covers(source_path(entry.source), wanted)]


def source_path(source: str) -> str:
    """Returns the path a Source cell names, without code marks or a `§<n>` section."""
    match = K_SOURCE_PATH.search(source.strip())
    if match is None:
        return ""
    return (match[1] or match[2]).split("§")[0].strip().strip("/")


def summary_line(entry: Entry, today: datetime.date) -> str:
    """Returns `ID Pri State <age>d: Title`."""
    return f"{entry.ident} {entry.priority} {entry.state} {entry.age_days(today)}d: {entry.title}"


def _priorities(text: str) -> tuple[str, ...]:
    """Returns the priorities a filter names, every one when it is empty."""
    names = tuple(K_AGE_LIMITS)
    if not text:
        return names
    match = K_PRIORITY_RANGE.match(text)
    if match is None:
        raise BacklogError(f"priority filter {text!r} is neither Pn nor Pn..Pm")
    first, last = names.index(match[1]), names.index(match[2] or match[1])
    return names[first : last + 1]


def _covers(source: str, path: str) -> bool:
    """Returns whether a source path and a wanted path are the same or one holds the other."""
    if not source or not path:
        return False
    return source == path or path.startswith(source + "/") or source.startswith(path + "/")
