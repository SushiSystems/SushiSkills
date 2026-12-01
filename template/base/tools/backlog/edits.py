# edits.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Makes the write changes of the backlog: add, set and close, each returning a new backlog."""

from __future__ import annotations

import dataclasses
import datetime
from dataclasses import dataclass

from tools.backlog.entry import (
    K_COLUMNS,
    K_DONE_WHEN_LENGTH,
    K_TITLE_LENGTH,
    BacklogError,
    Entry,
    entry_from_cells,
)
from tools.backlog.queries import source_path
from tools.backlog.store import Backlog


@dataclass(frozen=True, slots=True)
class NewEntry:
    """Holds what `backlog add` is given."""

    priority: str
    title: str
    done_when: str
    source: str = ""
    blocked_by: str = ""
    origin: str = ""
    is_decision: bool = False


def add_entry(
    backlog: Backlog, new: NewEntry, today: datetime.date
) -> tuple[Backlog, Entry]:
    """Returns the backlog with the entry added under the next number, and the entry.

    Raises:
        BacklogError: a value is too long, holds a `|` or is refused by its column.
    """
    _check_text("Title", new.title, K_TITLE_LENGTH)
    _check_text("Done when", new.done_when, K_DONE_WHEN_LENGTH)
    state = "decision" if new.is_decision else "blocked" if new.blocked_by else "open"
    cells = (
        f"B-{backlog.next_number}",
        new.priority,
        state,
        new.title,
        new.done_when,
        new.blocked_by,
        new.source,
        new.origin,
        today.isoformat(),
    )
    _check_cells(cells)
    entry = entry_from_cells(cells)
    return Backlog((*backlog.entries, entry), backlog.next_number + 1), entry


def set_column(backlog: Backlog, ident: str, column: str, value: str) -> Backlog:
    """Returns the backlog with one column of one entry changed.

    Raises:
        BacklogError: the ID or the column is unknown, or the column refuses the value.
    """
    if column not in K_COLUMNS or column == "ID":
        raise BacklogError(f"column {column!r} is not one of {', '.join(K_COLUMNS[1:])}")
    old = backlog.find(ident)
    cells = list(old.cells())
    cells[K_COLUMNS.index(column)] = value.strip()
    _check_cells(tuple(cells))
    new = entry_from_cells(tuple(cells))
    entries = tuple(new if entry.ident == ident else entry for entry in backlog.entries)
    return dataclasses.replace(backlog, entries=entries)


def close_entry(
    backlog: Backlog, ident: str, today: datetime.date, commit: str = ""
) -> tuple[Backlog, str]:
    """Returns the backlog without the entry, and the changelog line to edit and write.

    Raises:
        BacklogError: no entry has the ID.
    """
    entry = backlog.find(ident)
    remaining = tuple(other for other in backlog.entries if other.ident != ident)
    return dataclasses.replace(backlog, entries=remaining), changelog_line(entry, today, commit)


def changelog_line(entry: Entry, today: datetime.date, commit: str = "") -> str:
    """Returns `- <date> — <scope>: <Title> (<ID>[, <commit>][, `<source>`]).`"""
    path = source_path(entry.source)
    scope = path.split("/")[0].lower() if path else "repository"
    places = [entry.ident, *([commit] if commit else []), *([f"`{path}`"] if path else [])]
    return f"- {today.isoformat()} — {scope}: {entry.title} ({', '.join(places)})."


def _check_text(column: str, value: str, limit: int) -> None:
    """Refuses an empty or too long value."""
    if not value.strip():
        raise BacklogError(f"{column} is empty")
    if len(value) > limit:
        raise BacklogError(f"{column} has {len(value)} characters, at most {limit}")


def _check_cells(cells: tuple[str, ...]) -> None:
    """Refuses a cell that would break the table."""
    for column, cell in zip(K_COLUMNS, cells, strict=True):
        if "|" in cell or "\n" in cell:
            raise BacklogError(f"{column} may not hold a | or a line break")
