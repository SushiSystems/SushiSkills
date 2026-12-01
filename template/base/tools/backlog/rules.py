# rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks the backlog file: its shape, its IDs, its values and the age of each entry."""

from __future__ import annotations

import datetime
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from tools.backlog.entry import (
    K_AGE_LIMITS,
    K_COLUMNS,
    K_DONE_WHEN_LENGTH,
    K_TITLE_LENGTH,
    BacklogError,
    Entry,
    entry_from_cells,
)
from tools.backlog.store import K_BACKLOG, BacklogFile, Row, parse_backlog
from tools.finding import format_finding


@dataclass(frozen=True, slots=True)
class Problem:
    """Holds one finding before it is formatted: its line and its message."""

    line: int
    message: str


def rule_next_id(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem unless one "Next ID" line stands above the table."""
    if len(layout.next_lines) != 1:
        yield Problem(1, 'needs one "Next ID: B-<n>" line')
    elif layout.header_line and layout.next_lines[0][0] > layout.header_line:
        yield Problem(layout.next_lines[0][0], 'the "Next ID" line stands above the table')


def rule_table(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem when the table header is missing."""
    if layout.header_line == 0:
        yield Problem(1, f"needs the table headed | {' | '.join(K_COLUMNS)} |")


def rule_row_values(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem for each row whose ID, priority, state or date is refused."""
    for row in layout.rows:
        try:
            entry_from_cells(row.cells)
        except BacklogError as error:
            yield Problem(row.line, str(error))


def rule_required_cells(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem for an entry without a title, a done-when, or a blocker when blocked."""
    for row, entry in _entries(layout):
        if not entry.title or not entry.done_when:
            yield Problem(row.line, f"{entry.ident} needs a Title and a Done when")
        if entry.state == "blocked" and not entry.blocked_by:
            yield Problem(row.line, f"{entry.ident} is blocked and names no blocker")
        if len(entry.title) > K_TITLE_LENGTH or len(entry.done_when) > K_DONE_WHEN_LENGTH:
            yield Problem(row.line, f"{entry.ident} has a Title or a Done when over its length")


def rule_unique_ids(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem for an ID used twice or not below the "Next ID"."""
    next_number = layout.next_lines[0][1] if len(layout.next_lines) == 1 else None
    seen: set[int] = set()
    for row, entry in _entries(layout):
        if entry.number in seen:
            yield Problem(row.line, f"{entry.ident} appears twice")
        seen.add(entry.number)
        if next_number is not None and entry.number >= next_number:
            yield Problem(row.line, f"{entry.ident} is not below the Next ID B-{next_number}")


def rule_opened(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem for an entry opened in the future."""
    for row, entry in _entries(layout):
        if entry.opened > today:
            yield Problem(row.line, f"{entry.ident} was opened after today")


def rule_age(layout: BacklogFile, today: datetime.date) -> Iterator[Problem]:
    """Yields a problem for an entry older than its priority's limit."""
    for row, entry in _entries(layout):
        if entry.is_late(today):
            limit = K_AGE_LIMITS[entry.priority]
            age = entry.age_days(today)
            message = f"{entry.ident} is {age} days old, over {limit} for {entry.priority}"
            yield Problem(row.line, message)


K_RULES: tuple[Callable[[BacklogFile, datetime.date], Iterator[Problem]], ...] = (
    rule_next_id,
    rule_table,
    rule_row_values,
    rule_required_cells,
    rule_unique_ids,
    rule_opened,
    rule_age,
)


def check_backlog_text(text: str, today: datetime.date) -> list[str]:
    """Returns the findings of every rule over a backlog file's text."""
    layout = parse_backlog(text)
    return [
        format_finding(K_BACKLOG, problem.line, rule.__name__, problem.message)
        for rule in K_RULES
        for problem in rule(layout, today)
    ]


def check_backlog(root: Path, today: datetime.date | None = None) -> list[str]:
    """Returns the findings over the repository's backlog file."""
    path = root / K_BACKLOG
    if not path.is_file():
        return [format_finding(K_BACKLOG, 1, "rule_table", "the backlog file is missing")]
    return check_backlog_text(path.read_text(encoding="utf-8"), today or datetime.date.today())


def _entries(layout: BacklogFile) -> Iterator[tuple[Row, Entry]]:
    """Yields each row that reads as an entry, with its entry."""
    for row in layout.rows:
        try:
            yield row, entry_from_cells(row.cells)
        except BacklogError:
            continue
