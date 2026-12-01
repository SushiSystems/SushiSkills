# rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks each design topic against the format and every module against one owner."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from tools.design.topic import K_MODULES, K_STATUS, Topic, read_topics
from tools.finding import format_finding

K_SECTIONS = ("Problem", "Decision", "Design", "Phases", "Open questions")
K_STATUS_FORMS = re.compile(r"^(Open|Shipped|Superseded|Withdrawn) — \S")
K_STATUS_LENGTH = 160
K_PHASE_STATES = ("planned", "building", "built", "withdrawn")


def rule_sections(topic: Topic) -> Iterator[str]:
    """Yields a finding unless the `##` sections are exactly the five, in order."""
    found = tuple(line[3:].strip() for line in topic.lines if line.startswith("## "))
    if found != K_SECTIONS:
        message = f"the sections are {', '.join(K_SECTIONS)}, in order; found {', '.join(found)}"
        yield format_finding(topic.key, 1, "rule_sections", message)


def rule_status(topic: Topic) -> Iterator[str]:
    """Yields a finding for a status line that is missing, out of form or too long."""
    line = topic.line_of(K_STATUS)
    if not K_STATUS_FORMS.match(topic.status):
        yield format_finding(
            topic.key,
            line,
            "rule_status",
            "needs **Status:** Open|Shipped|Superseded|Withdrawn — ...",
        )
    elif len(topic.status) > K_STATUS_LENGTH:
        message = f"status over {K_STATUS_LENGTH} characters"
        yield format_finding(topic.key, line, "rule_status", message)


def rule_modules_line(topic: Topic) -> Iterator[str]:
    """Yields a finding for a topic without its Modules line."""
    if not topic.has_modules_line:
        yield format_finding(topic.key, 1, "rule_modules_line", f"needs a {K_MODULES} line")


def rule_phase_states(topic: Topic) -> Iterator[str]:
    """Yields a finding for each phase row whose state is not one of the four."""
    inside = False
    for number, line in enumerate(topic.lines, 1):
        if line.startswith("## "):
            inside = line == "## Phases"
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not inside or not line.startswith("|") or len(cells) < 3:
            continue
        if cells[0] in ("Id", "---") or set(cells[0]) <= {"-", ":"}:
            continue
        if cells[2] not in K_PHASE_STATES:
            states = ", ".join(K_PHASE_STATES)
            message = f"phase {cells[0]} has state {cells[2]!r}, not one of {states}"
            yield format_finding(topic.key, number, "rule_phase_states", message)


K_TOPIC_RULES: tuple[Callable[[Topic], Iterator[str]], ...] = (
    rule_sections,
    rule_status,
    rule_modules_line,
    rule_phase_states,
)


def rule_one_owner(topics: Sequence[Topic]) -> Iterator[str]:
    """Yields a finding for each module that a second topic names."""
    owners: dict[str, str] = {}
    for topic in topics:
        for module in topic.modules:
            if module in owners:
                message = f"module {module} is owned by {owners[module]} already"
                yield format_finding(topic.key, topic.line_of(K_MODULES), "rule_one_owner", message)
            owners.setdefault(module, topic.name)


def check_design(root: Path) -> list[str]:
    """Returns the findings of every topic rule and of the one-owner rule."""
    topics = read_topics(root)
    findings = [finding for topic in topics for rule in K_TOPIC_RULES for finding in rule(topic)]
    return findings + list(rule_one_owner(topics))
