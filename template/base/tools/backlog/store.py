# store.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads and writes docs/BACKLOG.md: its "Next ID" line and its one table."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.backlog.entry import K_COLUMNS, BacklogError, Entry, entry_from_cells
from tools.markdown import table_cells

K_BACKLOG = "docs/BACKLOG.md"
K_NEXT_ID = re.compile(r"^Next ID: B-(\d+)$")
K_ROW = re.compile(r"^\s*\|\s*B-\d+\s*\|")
K_HEADER = "| " + " | ".join(K_COLUMNS) + " |"
K_RULE = "| " + " | ".join("---" for _ in K_COLUMNS) + " |"


@dataclass(frozen=True, slots=True)
class Row:
    """Holds one table row as written: its line number and its stripped cells."""

    line: int
    cells: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Backlog:
    """Holds the entries and the number the next entry takes."""

    entries: tuple[Entry, ...]
    next_number: int

    def find(self, ident: str) -> Entry:
        """Returns the entry with an ID.

        Raises:
            BacklogError: no entry has it.
        """
        for entry in self.entries:
            if entry.ident == ident:
                return entry
        raise BacklogError(f"no entry {ident}")

    def open_ids(self) -> frozenset[str]:
        """Returns the ID of every entry, since a finished entry leaves the table."""
        return frozenset(entry.ident for entry in self.entries)


@dataclass(frozen=True, slots=True)
class BacklogFile:
    """Holds the backlog file as written, for the check and for rewriting it.

    `stray_lines` are the lines that look like an entry and stand outside the table.
    """

    lines: tuple[str, ...]
    next_lines: tuple[tuple[int, int], ...]
    header_line: int
    rows: tuple[Row, ...]
    stray_lines: tuple[int, ...] = ()

    def backlog(self) -> Backlog:
        """Returns the entries and the next number.

        Raises:
            BacklogError: the file is out of the shape the check accepts.
        """
        if len(self.next_lines) != 1:
            raise BacklogError(f'{K_BACKLOG} needs one "Next ID: B-<n>" line')
        if self.header_line == 0:
            raise BacklogError(f"{K_BACKLOG} has no table headed {K_HEADER}")
        entries = tuple(entry_from_cells(row.cells) for row in self.rows)
        return Backlog(entries, self.next_lines[0][1])


def parse_backlog(text: str) -> BacklogFile:
    """Returns the parts of a backlog file's text."""
    lines = tuple(text.splitlines())
    next_lines = tuple(
        (number, int(match[1]))
        for number, match in enumerate(map(K_NEXT_ID.match, lines), 1)
        if match
    )
    header_line = next((n for n, line in enumerate(lines, 1) if line == K_HEADER), 0)
    rows: list[Row] = []
    # The line under the header is the rule; a blank line ends no table, any other text does.
    for number in range(header_line + 2, len(lines) + 1 if header_line else 0):
        line = lines[number - 1]
        if line.startswith("|"):
            rows.append(Row(number, table_cells(line)))
        elif line.strip():
            break
    held = {row.line for row in rows}
    strays = tuple(n for n, line in enumerate(lines, 1) if K_ROW.match(line) and n not in held)
    return BacklogFile(lines, next_lines, header_line, tuple(rows), strays)


def read_backlog(root: Path) -> BacklogFile:
    """Returns the parts of the repository's backlog file.

    Raises:
        BacklogError: the file is missing or is not UTF-8 text, which a rewrite would damage.
    """
    path = root / K_BACKLOG
    if not path.is_file():
        raise BacklogError(f"no {K_BACKLOG}")
    try:
        return parse_backlog(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError as error:
        raise BacklogError(f"{K_BACKLOG} is not UTF-8 text: {error}") from error


def read_open_ids(root: Path) -> frozenset[str]:
    """Returns the open entry IDs, none when the backlog cannot be read, which its check reports."""
    try:
        return read_backlog(root).backlog().open_ids()
    except BacklogError:
        return frozenset()


def render_backlog(layout: BacklogFile, backlog: Backlog) -> str:
    """Returns the file text with the next number and the entries in place of the old ones."""
    if layout.header_line == 0 or len(layout.next_lines) != 1 or layout.stray_lines:
        raise BacklogError(f"{K_BACKLOG} is out of shape; run the backlog check")
    next_line = layout.next_lines[0][0]
    head = [
        f"Next ID: B-{backlog.next_number}" if number == next_line else line
        for number, line in enumerate(layout.lines[: layout.header_line - 1], 1)
    ]
    end = layout.rows[-1].line if layout.rows else layout.header_line + 1
    body = [_render_row(entry.cells()) for entry in _ordered(backlog.entries)]
    return "\n".join([*head, K_HEADER, K_RULE, *body, *layout.lines[end:]]) + "\n"


def write_backlog(root: Path, layout: BacklogFile, backlog: Backlog) -> None:
    """Writes the backlog over the repository's backlog file."""
    text = render_backlog(layout, backlog)
    (root / K_BACKLOG).write_text(text, encoding="utf-8", newline="\n")


def _ordered(entries: Sequence[Entry]) -> list[Entry]:
    """Returns the entries by number."""
    return sorted(entries, key=lambda entry: entry.number)


def _render_row(cells: tuple[str, ...]) -> str:
    """Returns one table row."""
    return "| " + " | ".join(cells) + " |"
