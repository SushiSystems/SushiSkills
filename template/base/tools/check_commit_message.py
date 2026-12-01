# check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks a commit message: its subject, its Backlog line and the pages it leaves behind."""

from __future__ import annotations

import re
import sys
from collections.abc import Callable, Collection, Iterator
from pathlib import Path

from tools.docs_follow import pages_left_behind, read_descriptions, staged_files

K_BACKLOG_LINE = re.compile(r"^Backlog: (B-\d+(, B-\d+)*|none \(\S.*\))$")
# Git trailers and the Docs and Tests lines may follow the Backlog line.
K_TRAILER = re.compile(r"^([A-Za-z-]+-by|Docs|Tests): ", re.IGNORECASE)
# Git writes these subjects itself.
K_GENERATED = ("Merge ", 'Revert "', "fixup! ", "squash! ")
K_TYPES = ("feat", "fix", "refactor", "perf", "test", "docs", "build", "chore")
K_SUBJECT = re.compile(
    r"^(" + "|".join(K_TYPES) + r")\([a-z0-9][a-z0-9_./-]*\)!?: [a-z0-9`].*[^.\s]$"
)
K_SUBJECT_LENGTH = 72


def has_backlog_line(message: str) -> bool:
    """Returns whether the last line, trailers aside, is a Backlog line."""
    lines = _lines(message)
    if lines and lines[0].startswith(K_GENERATED):
        return True
    content = [line for line in lines if line and not K_TRAILER.match(line)]
    return bool(content) and K_BACKLOG_LINE.match(content[-1]) is not None


def rule_backlog_line(message: str) -> Iterator[str]:
    """Yields a problem when the message lacks its Backlog line."""
    if not has_backlog_line(message):
        yield 'the message must end with "Backlog: B-<n>" or "Backlog: none (<reason>)"'


def rule_subject(message: str) -> Iterator[str]:
    """Yields a problem for a subject outside `type(scope): sentence` under 72 characters."""
    lines = _lines(message)
    subject = lines[0] if lines else ""
    if subject.startswith(K_GENERATED):
        return
    if not K_SUBJECT.match(subject):
        types = "|".join(K_TYPES)
        yield f"the subject is ({types})(scope): lower-case sentence, no final period"
    elif len(subject) >= K_SUBJECT_LENGTH:
        yield f"the subject has {len(subject)} characters, under {K_SUBJECT_LENGTH} allowed"


K_RULES: tuple[Callable[[str], Iterator[str]], ...] = (rule_subject, rule_backlog_line)


def check_message(message: str, root: Path, changed: Collection[str]) -> list[str]:
    """Returns every problem of a message, the pages left behind by its changes included."""
    problems = [problem for rule in K_RULES for problem in rule(message)]
    for page in pages_left_behind(read_descriptions(root), changed, message):
        problems.append(f"{page} describes a changed file; stage it or add a Docs line")
    return problems


def main(root: Path, arguments: list[str]) -> int:
    """Returns 1, printing each problem, when the message file is refused."""
    if len(arguments) != 1:
        print("usage: python -m tools commit-msg <message file>", file=sys.stderr)
        return 2
    message = Path(arguments[0]).read_text(encoding="utf-8")
    problems = check_message(message, root, staged_files(root))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


def _lines(message: str) -> list[str]:
    """Returns the message lines without git's comment lines."""
    return [line.rstrip() for line in message.splitlines() if not line.startswith("#")]
