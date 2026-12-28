# session_record.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Turns a finished session, and the change it left, into the fields of a record."""

from __future__ import annotations

from collections.abc import Sequence

from contamination.breach_rules import find_added_breaches
from contamination.case_file import Check
from contamination.harness import Session

#: Maps the path of each file to its text.
Files = dict[str, str]
#: Names the folder that shows a session read this tool and its cases.
K_OWN_FOLDER = "contamination"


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


def describe_session(session: Session) -> dict[str, object]:
    """Returns what a session loaded, whether it saw the cases, and its cost."""
    return {
        "saw_the_cases": any(K_OWN_FOLDER in path for path in session.reads),
        "skills": sorted(set(session.skills)),
        "cost_usd": round(session.cost_usd, 4),
    }
