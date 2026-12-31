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
from tools.backlog.entry import K_AGE_LIMITS, K_COLUMNS, BacklogError
from tools.backlog.lock import backlog_lock
from tools.backlog.permission import ask_owner, origin_with, require_owner
from tools.backlog.queries import (
    EntryFilter,
    entries_on,
    filter_entries,
    next_entries,
    summary_line,
)
from tools.backlog.rules import check_backlog
from tools.backlog.store import K_BACKLOG, read_backlog, write_backlog
from tools.repository_files import normal_path

K_NEXT_COUNT = 5
K_APPROVED_HELP = "the owner's own words, when they allowed a P2 or P3 entry"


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
    approved = options.approved
    require_owner(options.priority, options.title, options.done_when, approved, options.ask)
    new = NewEntry(
        options.priority,
        options.title,
        options.done_when,
        options.source or "",
        options.blocked_by or "",
        origin_with(options.origin or "", approved),
        options.decision,
    )
    with backlog_lock(root):
        layout = read_backlog(root)
        backlog, entry = add_entry(layout.backlog(), new, today)
        write_backlog(root, layout, backlog)
    print(entry.ident)
    return 0


def _set(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Changes one column of an entry; making it a P2 or P3 needs the owner's permission."""
    ident, column, value = options.ident, options.column, options.value
    old = read_backlog(root).backlog()
    new = set_column(old, ident, column, value).find(ident)
    if new.priority != old.find(ident).priority:
        require_owner(new.priority, new.title, new.done_when, options.approved, options.ask)
    elif options.approved:
        raise BacklogError("--approved goes with a change of Pri")
    # The owner may take minutes to answer, so the file is read again before it is written.
    with backlog_lock(root):
        layout = read_backlog(root)
        backlog = set_column(layout.backlog(), ident, column, value)
        if options.approved:
            origin = origin_with(backlog.find(ident).origin, options.approved)
            backlog = set_column(backlog, ident, "Origin", origin)
        write_backlog(root, layout, backlog)
    return 0


def _close(root: Path, options: argparse.Namespace, today: datetime.date) -> int:
    """Deletes an entry and prints the changelog line to write."""
    with backlog_lock(root):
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
    late = EntryFilter("", "", True)
    for entry in filter_entries(read_backlog(root).backlog().entries, late, today):
        print(f"late: {summary_line(entry, today)}")
    return 1 if findings else 0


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
    return normal_path(path)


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
    adding.add_argument("--approved", default="", help=K_APPROVED_HELP)
    setting = commands.add_parser("set", help="change one column of an entry")
    for name in ("ident", "column", "value"):
        setting.add_argument(name)
    setting.add_argument("--approved", default="", help=K_APPROVED_HELP)
    closing = commands.add_parser("close", help="delete an entry and print its changelog line")
    closing.add_argument("ident")
    closing.add_argument("--commit", help="the commit that did the work, when it exists")
    commands.add_parser("check", help="check the backlog; exits 1 on a finding")
    return parser
