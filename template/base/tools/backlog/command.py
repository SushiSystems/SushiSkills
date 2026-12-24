# command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Parses `python -m tools backlog <command>` and prints what each command answers."""

from __future__ import annotations

import argparse
import datetime
import sys
from collections.abc import Callable
from pathlib import Path

from tools.backlog.edits import NewEntry, add_entry, close_entry, set_column
from tools.backlog.permission import K_ASKED_PRIORITIES, ask_owner
from tools.backlog.entry import K_AGE_LIMITS, K_COLUMNS, BacklogError
from tools.backlog.queries import (
    EntryFilter,
    entries_on,
    filter_entries,
    next_entries,
    summary_line,
)
from tools.backlog.rules import check_backlog
from tools.backlog.store import K_BACKLOG, read_backlog, write_backlog

K_NEXT_COUNT = 5


def main(
    root: Path,
    arguments: list[str],
    today: datetime.date | None = None,
    ask: Callable[[str], bool] = ask_owner,
) -> int:
    """Runs one backlog command and returns its exit code."""
    options = _parser().parse_args(arguments)
    options.ask = ask
    try:
        return K_HANDLERS[options.command](root, options, today or datetime.date.today())
    except BacklogError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


def _next(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Prints the entries to take, first to last."""
    for entry in next_entries(read_backlog(root).backlog().entries, options.count):
        print(summary_line(entry, today))
    return 0


def _list(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Prints the entries that pass the filters."""
    wanted = EntryFilter(options.state or "", options.priority or "", options.late)
    for entry in filter_entries(read_backlog(root).backlog().entries, wanted, today):
        print(summary_line(entry, today))
    return 0


def _show(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Prints every column of one entry."""
    entry = read_backlog(root).backlog().find(options.ident)
    for column, cell in zip(K_COLUMNS, entry.cells(), strict=True):
        print(f"{column}: {cell}")
    return 0


def _here(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Prints the entries whose Source covers each path."""
    entries = read_backlog(root).backlog().entries
    for path in options.paths:
        relative = _relative(root, path)
        for entry in entries_on(entries, relative):
            print(summary_line(entry, today))
    return 0


def _add(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Adds an entry and prints its ID; a P2 or P3 entry only when the owner allows it."""
    question = _question(root, options.priority, options.title, options.done_when)
    if options.priority in K_ASKED_PRIORITIES and not options.ask(question):
        print(f"error: the owner did not allow a {options.priority} entry", file=sys.stderr)
        return 1
    layout = read_backlog(root)
    new = NewEntry(
        options.priority,
        options.title,
        options.done_when,
        options.source or "",
        options.blocked_by or "",
        options.origin or "",
        options.decision,
    )
    backlog, entry = add_entry(layout.backlog(), new, today)
    write_backlog(root, layout, backlog)
    print(entry.ident)
    return 0


def _question(root: Path, priority: str, title: str, done_when: str) -> str:
    """Returns what the owner reads before answering."""
    return f"Open a {priority} backlog entry?\n\n{title}\n\nDone when: {done_when}\n\n{root}"


def _set(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Changes one column of an entry; making it a P2 or P3 needs the owner's permission."""
    layout = read_backlog(root)
    backlog = set_column(layout.backlog(), options.ident, options.column, options.value)
    old, new = layout.backlog().find(options.ident), backlog.find(options.ident)
    if new.priority != old.priority and new.priority in K_ASKED_PRIORITIES:
        if not options.ask(_question(root, new.priority, new.title, new.done_when)):
            print(f"error: the owner did not allow a {new.priority} entry", file=sys.stderr)
            return 1
    write_backlog(root, layout, backlog)
    return 0


def _close(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Deletes an entry and prints the changelog line to write."""
    layout = read_backlog(root)
    backlog, line = close_entry(layout.backlog(), options.ident, today, options.commit or "")
    write_backlog(root, layout, backlog)
    print(line)
    return 0


def _check(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Prints each finding, then each late entry, which fails nothing."""
    findings = check_backlog(root, today)
    for finding in findings:
        print(finding)
    if findings:
        return 1
    late = EntryFilter("", "", True)
    for entry in filter_entries(read_backlog(root).backlog().entries, late, today):
        print(f"late: {summary_line(entry, today)}")
    return 0


K_HANDLERS: dict[str, Callable[[Path, argparse.Namespace, datetime.date], int]] = {
    "next": _next,
    "list": _list,
    "show": _show,
    "here": _here,
    "add": _add,
    "set": _set,
    "close": _close,
    "check": _check,
}


def _relative(root: Path, path: str) -> str:
    """Returns a path from the root, whether given from the root or from the current folder."""
    candidate = Path(path)
    resolved = candidate.resolve() if candidate.is_absolute() or candidate.exists() else None
    if resolved is not None and resolved.is_relative_to(root.resolve()):
        return resolved.relative_to(root.resolve()).as_posix()
    return path.replace("\\", "/")


def _parser() -> argparse.ArgumentParser:
    """Returns the parser of every backlog command."""
    parser = argparse.ArgumentParser(
        prog="python -m tools backlog", description=f"Reads and writes {K_BACKLOG}."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("next", help="the entries to take, first to last").add_argument(
        "--count", type=int, default=K_NEXT_COUNT
    )
    listing = commands.add_parser("list", help="the entries, filtered")
    listing.add_argument("--state")
    listing.add_argument("--priority", help="Pn or Pn..Pm")
    listing.add_argument("--late", action="store_true", help="only entries past their age limit")
    commands.add_parser("show", help="every column of one entry").add_argument("ident")
    commands.add_parser("here", help="the entries on a path").add_argument("paths", nargs="+")
    adding = commands.add_parser("add", help="add an entry and print its ID")
    adding.add_argument("--priority", required=True, choices=tuple(K_AGE_LIMITS))
    adding.add_argument("--title", required=True)
    adding.add_argument("--done-when", required=True)
    adding.add_argument("--source")
    adding.add_argument("--blocked-by")
    adding.add_argument("--origin")
    adding.add_argument("--decision", action="store_true")
    setting = commands.add_parser("set", help="change one column of an entry")
    for name in ("ident", "column", "value"):
        setting.add_argument(name)
    closing = commands.add_parser("close", help="delete an entry and print its changelog line")
    closing.add_argument("ident")
    closing.add_argument("--commit", help="the commit that did the work, when it exists")
    commands.add_parser("check", help="check the backlog; exits 1 on a finding")
    return parser
