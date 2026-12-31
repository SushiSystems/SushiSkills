# check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks a commit message: its subject, its test and the pages it leaves behind."""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Callable, Collection, Iterator
from pathlib import Path

from tools.commit_base import commit_base, is_merging
from tools.docs_follow import (
    pages_left_behind,
    read_descriptions,
    readmes_left_behind,
    staged_files,
    tree_files,
)
from tools.text_files import read_text

# Git writes these subjects itself.
K_GENERATED = ("Merge ", 'Revert "', "fixup! ", "squash! ")
K_TYPES = ("feat", "fix", "refactor", "perf", "test", "docs", "build", "chore")
K_SUBJECT = re.compile(
    r"^(" + "|".join(K_TYPES) + r")\([a-z0-9][a-z0-9_./-]*\)!?: [a-z0-9`].*[^.\s]$"
)
K_SUBJECT_LENGTH = 72
K_TESTED_SUBJECT = re.compile(r"^(feat|fix)\(")
K_NO_TESTS = re.compile(r"^Tests: none \(\S.*\)$")
K_TEST_PATH = re.compile(r"(^|/)tests/|(^|/)test_[^/]*$|\.test\.tsx?$")


def rule_subject(message: str, changed: Collection[str] = ()) -> Iterator[str]:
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


def rule_tests(message: str, changed: Collection[str]) -> Iterator[str]:
    """Yields a problem for a fix or feature that stages no test and gives no reason."""
    lines = _lines(message)
    if not lines or not K_TESTED_SUBJECT.match(lines[0]):
        return
    if any(K_TEST_PATH.search(key) for key in changed):
        return
    if not any(K_NO_TESTS.match(line) for line in lines):
        yield "a feat or fix commit stages a test, or says Tests: none (<reason>)"


K_RULES: tuple[Callable[[str, Collection[str]], Iterator[str]], ...] = (rule_subject, rule_tests)


def check_message(message: str, root: Path, base: str) -> list[str]:
    """Returns every problem of a message, the pages its changes against a commit leave included."""
    changed = staged_files(root, base)
    problems = [problem for rule in K_RULES for problem in rule(message, changed)]
    for page in pages_left_behind(read_descriptions(root), changed, message):
        problems.append(f"{page} describes a changed file; stage it or add a Docs line")
    before = tree_files(root, base)
    for page in readmes_left_behind(before, tree_files(root), changed, message) if before else []:
        problems.append(f"{page} lists a folder that gained or lost an entry; stage it")
    return problems


def main(root: Path, arguments: list[str]) -> int:
    """Returns 1, printing each problem, when the message file is refused."""
    if len(arguments) != 1:
        print("usage: python -m tools commit-msg <message file>", file=sys.stderr)
        return 2
    message = read_text(Path(arguments[0]))
    # A merge brings changes their own commits were judged for.
    if is_merging(root):
        problems = list(rule_subject(message))
    else:
        problems = check_message(message, root, commit_base(root, os.environ))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


def _lines(message: str) -> list[str]:
    """Returns the message lines without git's comment lines."""
    return [line.rstrip() for line in message.splitlines() if not line.startswith("#")]
