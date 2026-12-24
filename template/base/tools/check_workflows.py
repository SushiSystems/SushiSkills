# check_workflows.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each pull-request workflow runs the check command on every required platform."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from tools.finding import format_finding
from tools.settings import read_table

K_WORKFLOWS = ".github/workflows"
K_CHECK_COMMAND = "python -m tools check"
K_PLATFORMS = ("windows-latest", "ubuntu-latest")
K_TRIGGER = "pull_request"
#: A YAML comment: `#` at a line's start or after a space.
K_COMMENT = re.compile(r"(^|\s)#.*$", re.MULTILINE)


def rule_runs_check(key: str, text: str, platforms: Sequence[str]) -> Iterator[str]:
    """Yields a finding for a workflow that never runs the check command."""
    if K_CHECK_COMMAND not in text:
        yield format_finding(key, 1, "rule_runs_check", f"never runs {K_CHECK_COMMAND}")


def rule_platforms(key: str, text: str, platforms: Sequence[str]) -> Iterator[str]:
    """Yields a finding for each required platform the workflow does not name."""
    for platform in platforms:
        if platform not in text:
            yield format_finding(key, 1, "rule_platforms", f"skips the platform {platform}")


K_RULES: tuple[Callable[[str, str, Sequence[str]], Iterator[str]], ...] = (
    rule_runs_check,
    rule_platforms,
)


def without_comments(text: str) -> str:
    """Returns a workflow's text with its comments removed, so a comment satisfies no rule."""
    return K_COMMENT.sub(r"\1", text)


def check_workflows(root: Path) -> list[str]:
    """Returns the findings over every workflow a pull request triggers."""
    folder = root / K_WORKFLOWS
    if not folder.is_dir():
        return []
    platforms = tuple(read_table(root, "ci").get("platforms", K_PLATFORMS))
    findings = []
    for path in sorted([*folder.glob("*.yml"), *folder.glob("*.yaml")]):
        text = without_comments(path.read_text(encoding="utf-8"))
        if K_TRIGGER not in text:
            continue
        key = path.relative_to(root).as_posix()
        findings += [finding for rule in K_RULES for finding in rule(key, text, platforms)]
    return findings
