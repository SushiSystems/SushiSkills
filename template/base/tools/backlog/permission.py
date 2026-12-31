# permission.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Asks the owner at the terminal whether an entry may be opened; without one nobody is asked."""

from __future__ import annotations

import sys
from collections.abc import Callable

from tools.backlog.entry import BacklogError

#: The priorities that need the owner's permission (the `backlog` skill, step 4).
K_ASKED_PRIORITIES = ("P2", "P3")
K_YES = ("y", "yes")
K_APPROVED = "approved: "


def is_at_terminal() -> bool:
    """Returns whether a person can read the question and type an answer."""
    return all(stream is not None and stream.isatty() for stream in (sys.stdin, sys.stdout))


def ask_owner(
    question: str,
    at_terminal: Callable[[], bool] = is_at_terminal,
    read: Callable[[str], str] = input,
) -> bool:
    """Returns whether the owner allows the entry; no terminal and no answer both mean no.

    Args:
        at_terminal: Tells whether there is a terminal to ask at.
        read: Prints a prompt and returns the line typed after it.
    """
    if not at_terminal():
        return False
    try:
        answer = read(f"{question}\n\nOpen it? [y/N] ")
    except (EOFError, KeyboardInterrupt):
        return False
    return answer.strip().casefold() in K_YES


def require_owner(
    priority: str, title: str, done_when: str, approved: str, ask: Callable[[str], bool]
) -> None:
    """Returns when an entry of a priority may be written.

    Args:
        approved: The words the owner allowed it with, empty when they were not asked yet.

    Raises:
        BacklogError: the owner did not allow it, or words were given for an entry that needs none.
    """
    if priority not in K_ASKED_PRIORITIES:
        if approved:
            raise BacklogError(f"--approved goes with P2 and P3; {priority} needs none")
        return
    if approved or ask(f"Open a {priority} backlog entry?\n\n{title}\n\nDone when: {done_when}"):
        return
    raise BacklogError(
        f"a {priority} entry needs the owner's permission, and nothing was written. "
        f'Proposal: "{title}", done when: {done_when}. Finish it in the change, or ask the owner '
        'and run the command again with --approved "<their words>"'
    )


def origin_with(origin: str, approved: str) -> str:
    """Returns an Origin cell that ends with the owner's words, in place of any it held."""
    if not approved:
        return origin
    kept = origin.partition(K_APPROVED)[0].rstrip("; ")
    return "; ".join(part for part in (kept, f"{K_APPROVED}{approved.strip()}") if part)
