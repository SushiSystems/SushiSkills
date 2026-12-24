# rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks each design topic against the format and every module against one owner."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from tools.design.topic import K_ABOUT, K_MODULES, K_STATUS, Topic, read_topics
from tools.finding import format_finding

K_SECTIONS = ("Problem", "Solution", "Literature review", "Design", "Phases", "Open questions")
#: The four status forms of `AGENT_WORK.md`.
K_STATUS_FORMS = re.compile(
    r"^(?:Open — \S"
    r"|Shipped — \d{4}-\d{2}-\d{2}(?:$|\. \S)"
    r"|Superseded — \d{4}-\d{2}-\d{2} by \S"
    r"|Withdrawn — \d{4}-\d{2}-\d{2}, \S)"
)
K_STATUS_LENGTH = 160
K_PHASE_COLUMNS = ["Id", "Phase", "State"]
K_PHASE_STATES = ("planned", "building", "built", "verified", "withdrawn")
K_CLOSED_STATES = ("verified", "withdrawn")


def rule_sections(topic: Topic) -> Iterator[str]:
    """Yields a finding unless the `##` sections are exactly the six, in order."""
    found = tuple(line[3:].strip() for _, line in topic.body if line.startswith("## "))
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


def rule_about(topic: Topic) -> Iterator[str]:
    """Yields a finding for a topic of no module that does not say what it is."""
    if topic.has_modules_line and not topic.modules and not topic.about:
        message = f"a topic of no module needs an {K_ABOUT} line"
        yield format_finding(topic.key, topic.line_of(K_MODULES), "rule_about", message)


def rule_phase_table(topic: Topic) -> Iterator[str]:
    """Yields a finding for a Phases section out of format: its columns, ids and states."""
    section = topic.section("Phases")
    if section is None:
        return
    heading, body = section[0][0], section[1:]
    rows = [(number, _cells(line)) for number, line in body if line.startswith("|")]
    if not rows:
        if not any(line.strip() == "None." for _, line in body):
            message = f"Phases holds a table of {', '.join(K_PHASE_COLUMNS)}, or None."
            yield format_finding(topic.key, heading, "rule_phase_table", message)
        return
    if rows[0][1] != K_PHASE_COLUMNS:
        message = f"the phase table has the columns {', '.join(K_PHASE_COLUMNS)}"
        yield format_finding(topic.key, rows[0][0], "rule_phase_table", message)
        return
    for place, (number, cells) in enumerate(rows[2:], 1):
        for message in _row_problems(place, cells):
            yield format_finding(topic.key, number, "rule_phase_table", message)


def rule_shipped(topic: Topic) -> Iterator[str]:
    """Yields a finding when the status and the phase states disagree on the topic being shipped."""
    states = [cells[2] for cells in _phase_rows(topic)]
    closed = bool(states) and all(state in K_CLOSED_STATES for state in states)
    line = topic.line_of(K_STATUS)
    if closed and topic.status.startswith("Open"):
        message = "every phase is verified or withdrawn: the status is Shipped"
        yield format_finding(topic.key, line, "rule_shipped", message)
    elif states and not closed and topic.status.startswith("Shipped"):
        message = "a Shipped topic has every phase verified or withdrawn"
        yield format_finding(topic.key, line, "rule_shipped", message)


def _cells(line: str) -> list[str]:
    """Returns the trimmed cells of a table row."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _phase_rows(topic: Topic) -> list[list[str]]:
    """Returns the rows of a phase table of the right columns, none otherwise."""
    section = topic.section("Phases") or ()
    rows = [_cells(line) for _, line in section if line.startswith("|")]
    if not rows or rows[0] != K_PHASE_COLUMNS:
        return []
    return [cells for cells in rows[2:] if len(cells) == len(K_PHASE_COLUMNS)]


def _row_problems(place: int, cells: list[str]) -> Iterator[str]:
    """Yields what is wrong with the phase row at a place in the table."""
    if len(cells) != len(K_PHASE_COLUMNS):
        yield f"a phase row has {len(K_PHASE_COLUMNS)} cells, not {len(cells)}"
        return
    if cells[0] != str(place):
        yield f"phase id {cells[0]!r} is {place}: ids are 1, 2, 3 in table order"
    if cells[2] not in K_PHASE_STATES:
        states = ", ".join(K_PHASE_STATES)
        yield f"phase {cells[0]} has state {cells[2]!r}, not one of {states}"


K_TOPIC_RULES: tuple[Callable[[Topic], Iterator[str]], ...] = (
    rule_sections,
    rule_status,
    rule_modules_line,
    rule_about,
    rule_phase_table,
    rule_shipped,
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
