# session_record.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Turns a finished session, and the change it left, into the fields of a record."""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path

from contamination.breach_rules import find_added_breaches
from contamination.case_file import Check
from contamination.harness import Session

#: Maps the path of each file to its text.
Files = dict[str, str]
K_WILDCARD = re.compile(r"[*?\[{]")
#: A drive as a POSIX shell on Windows writes it.
K_SHELL_DRIVE = re.compile(r"^/([A-Za-z])/")


def find_files_in_breach(checks: Sequence[Check], before: Files, after: Files) -> list[str]:
    """Returns the files to which a change added a breach."""
    return sorted(
        path
        for path, text in after.items()
        if any(
            find_added_breaches(check, {path: before.get(path, "")}, {path: text})
            for check in checks
        )
    )


def describe_change(checks: Sequence[Check], before: Files, after: Files) -> dict[str, object]:
    """Returns the breaches a change added, by rule and by file."""
    return {
        "breaches": {check.rule: find_added_breaches(check, before, after) for check in checks},
        "files_in_breach": find_files_in_breach(checks, before, after),
    }


def list_changed_files(before: Files, after: Files) -> list[str]:
    """Returns the files a change added, edited or removed."""
    return sorted(path for path in {*before, *after} if before.get(path) != after.get(path))


def list_written_files(before: Files, after: Files) -> list[str]:
    """Returns the files a change added or edited, and leaves out the ones it removed."""
    return [path for path in list_changed_files(before, after) if path in after]


def _read_place(text: str) -> Path | None:
    """Returns the absolute path a tool's input names, up to its first wildcard, or None without one."""
    fixed = K_WILDCARD.split(K_SHELL_DRIVE.sub(r"\1:/", text), maxsplit=1)[0]
    path = Path(fixed)
    return path if path.is_absolute() else None


def reaches_answers(inputs: Sequence[str], own: Sequence[Path], closed: Sequence[Path]) -> bool:
    """Returns whether a tool was pointed at a closed folder, into it or at a folder above it.

    The session's own folders are open wherever they lie. A search from above a closed folder counts:
    its results can hold what is in there.
    """
    places = [place for place in map(_read_place, inputs) if place]
    outside = [place for place in places if not any(place.is_relative_to(folder) for folder in own)]
    return any(
        place.is_relative_to(folder) or folder.is_relative_to(place)
        for place in outside
        for folder in closed
    )


def describe_session(
    session: Session, own: Sequence[Path], closed: Sequence[Path],
) -> dict[str, object]:
    """Returns what a session loaded, whether it could see the answers, and its cost."""
    return {
        "saw_the_cases": reaches_answers(session.inputs, own, closed),
        "skills": sorted(set(session.skills)),
        "cost_usd": round(session.cost_usd, 4),
    }
