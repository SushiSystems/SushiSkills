# entry.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds one backlog entry, its columns and the values each column takes."""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass

K_COLUMNS = (
    "ID",
    "Pri",
    "State",
    "Title",
    "Done when",
    "Blocked by",
    "Source",
    "Origin",
    "Opened",
)
#: Each priority and the days after which an entry of it is late (the `backlog` skill).
K_AGE_LIMITS = {"P0": 2, "P1": 14, "P2": 90, "P3": 180}
K_STATES = ("open", "blocked", "unmeasured", "decision")
K_ID = re.compile(r"^B-(\d+)$")
K_TITLE_LENGTH = 90
K_DONE_WHEN_LENGTH = 160


class BacklogError(Exception):
    """Reports a backlog that cannot be read or a change it refuses."""


@dataclass(frozen=True, slots=True)
class Entry:
    """Holds the nine cells of one entry."""

    number: int
    priority: str
    state: str
    title: str
    done_when: str
    blocked_by: str
    source: str
    origin: str
    opened: datetime.date

    @property
    def ident(self) -> str:
        """Returns the ID, `B-<n>`."""
        return f"B-{self.number}"

    def cells(self) -> tuple[str, ...]:
        """Returns the cells in column order."""
        return (
            self.ident,
            self.priority,
            self.state,
            self.title,
            self.done_when,
            self.blocked_by,
            self.source,
            self.origin,
            self.opened.isoformat(),
        )

    def age_days(self, today: datetime.date) -> int:
        """Returns the days since the entry was opened."""
        return (today - self.opened).days

    def is_late(self, today: datetime.date) -> bool:
        """Returns whether the entry is older than its priority allows."""
        return self.age_days(today) > K_AGE_LIMITS[self.priority]


def entry_from_cells(cells: tuple[str, ...]) -> Entry:
    """Returns the entry a row holds.

    Raises:
        BacklogError: the row lacks a column or holds a value its column refuses.
    """
    if len(cells) != len(K_COLUMNS):
        raise BacklogError(f"a row has {len(K_COLUMNS)} columns, not {len(cells)}")
    match = K_ID.match(cells[0])
    if match is None:
        raise BacklogError(f"ID {cells[0]!r} is not B-<n>")
    if cells[1] not in K_AGE_LIMITS:
        raise BacklogError(f"priority {cells[1]!r} is not one of {', '.join(K_AGE_LIMITS)}")
    if cells[2] not in K_STATES:
        raise BacklogError(f"state {cells[2]!r} is not one of {', '.join(K_STATES)}")
    try:
        opened = datetime.date.fromisoformat(cells[8])
    except ValueError as error:
        raise BacklogError(f"Opened {cells[8]!r} is not a date") from error
    return Entry(int(match[1]), *cells[1:8], opened)
