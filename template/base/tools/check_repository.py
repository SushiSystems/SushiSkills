# check_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks each Markdown page: changelog, skill front matter, links and cited paths."""

from __future__ import annotations

import datetime
import os
import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from tools.finding import format_finding
from tools.markdown import body_lines, relative_links
from tools.repository_files import list_files, normal_path
from tools.text_files import read_lines

K_CHANGELOG = "docs/reference/CHANGELOG.md"
K_INLINE_CODE = re.compile(r"`[^`]*`")
K_CODE_SPAN = re.compile(r"`([^`]+)`")
K_DESCRIBES = "**Describes:**"
K_DESCRIBES_LINES = 12
K_UNRELEASED = "## Unreleased"
K_RELEASE = re.compile(r"^## v\d+\.\d+\.\d+ — (\d{4}-\d{2}-\d{2})$")
K_ENTRY = re.compile(r"^- (\d{4}-\d{2}-\d{2}) — [a-z0-9][a-z0-9_./-]*: [A-Z].*\(([^()]+)\)\.$")
K_ENTRY_LENGTH = 240
K_ENTRY_PLACES = 5
#: The most lines each kind of page holds (the `documentation` skill, "Size").
K_ROOT_README_LINES = 120
K_MANUAL_LINES = 600
K_MODULE_README_LINES = 800
K_DESIGN_LINES = 400
K_DESIGN_DOCUMENT = re.compile(r"^docs/design/[^/]+/README\.md$")
#: Pages the sizes do not bind: lists, history and pages with their own budget.
K_UNSIZED = (
    "docs/BACKLOG.md",
    "docs/backlog/",
    "docs/agent/",
    "docs/archive/",
    K_CHANGELOG,
    "skills/",
    "tools/",
)


#: Pages whose cited paths may be gone or yet to come.
K_UNCITED = (*K_UNSIZED, "docs/design/")
#: A code span that is a path: folders and a name, with no placeholder, option or glob.
K_PATH = re.compile(r"^(?:\./)?[\w.-]+(?:[/\\][\w.-]+)+[/\\]?$|^[\w.-]+/$")


@dataclass(frozen=True, slots=True)
class Page:
    """Holds one Markdown file and its path from the repository root."""

    root: Path
    key: str
    lines: tuple[str, ...]


def collect(root: Path) -> list[Page]:
    """Returns every Markdown file that is neither ignored nor foreign."""
    return [
        Page(root, key, read_lines(root / key))
        for key in list_files(root, (".md",))
    ]


def rule_changelog(page: Page) -> Iterator[str]:
    """Yields a finding for each changelog heading or entry out of the documented shape."""
    if page.key != K_CHANGELOG:
        return
    headings = [(n, line) for n, line in enumerate(page.lines, 1) if line.startswith("## ")]
    if not headings or headings[0][1] != K_UNRELEASED:
        yield _issue(page, 1, "rule_changelog", f'the first section is "{K_UNRELEASED}"')
    for number, line in headings[1:]:
        if not K_RELEASE.match(line):
            yield _issue(page, number, "rule_changelog", "a release heading is ## vX.Y.Z — date")
    if len(headings) > 2:
        message = "keep Unreleased and the latest release only"
        yield _issue(page, headings[2][0], "rule_changelog", message)
    previous: datetime.date | None = None
    for number, line in enumerate(page.lines, 1):
        if line.startswith("## "):
            previous = None
        elif line.strip() and not line.startswith("# "):
            problem, previous = _entry_problem(line, previous)
            if problem:
                yield _issue(page, number, "rule_changelog", problem)


def rule_skill(page: Page) -> Iterator[str]:
    """Yields a finding when a SKILL.md lacks its name or its description."""
    parts = page.key.split("/")
    if len(parts) != 3 or parts[0] != "skills" or parts[2] != "SKILL.md":
        return
    head = page.lines[:4]
    if f"name: {parts[1]}" not in head:
        yield _issue(page, 2, "rule_skill", f'front matter needs "name: {parts[1]}"')
    prefix = "description:"
    if not any(line.startswith(prefix) and line[len(prefix) :].strip() for line in head):
        yield _issue(page, 3, "rule_skill", "front matter needs a description")


def rule_links(page: Page) -> Iterator[str]:
    """Yields a finding for each relative link that leaves the repository or has no file."""
    folder = (page.root / page.key).parent
    top = page.root.resolve()
    for number, target in relative_links(page.lines):
        wanted = Path(os.path.normpath(folder.resolve() / target))
        if not wanted.is_relative_to(top):
            message = f"link leaves the repository: {target}"
            yield _issue(page, number, "rule_links", message)
        elif not wanted.exists():
            yield _issue(page, number, "rule_links", f"broken link {target}")


def rule_describes(page: Page) -> Iterator[str]:
    """Yields a finding for each path a Describes line cites that the repository lacks."""
    for number, line in enumerate(page.lines[:K_DESCRIBES_LINES], 1):
        if not line.startswith(K_DESCRIBES):
            continue
        for cited in K_CODE_SPAN.findall(line):
            if not _exists(page.root, cited):
                yield _issue(page, number, "rule_describes", f"describes a missing path {cited}")


def rule_cited_paths(page: Page) -> Iterator[str]:
    """Yields a finding for each path in code that starts at an entry of the root and is not there."""
    if page.key.startswith(K_UNCITED):
        return
    for number, line in body_lines(page.lines):
        for cited in K_CODE_SPAN.findall(line) if not line.startswith(K_DESCRIBES) else ():
            path = normal_path(cited) if K_PATH.match(cited) else ""
            top = path.split("/")[0]
            if top != ".." and (page.root / top).exists() and not _exists(page.root, path):
                yield _issue(page, number, "rule_cited_paths", f"cites a missing path {cited}")


def rule_length(page: Page) -> Iterator[str]:
    """Yields a finding for a page over the most lines its kind holds."""
    limit = _line_limit(page.key)
    if limit and len(page.lines) > limit:
        message = f"{len(page.lines)} lines; this page holds at most {limit}"
        yield _issue(page, limit + 1, "rule_length", message)


K_RULES: tuple[Callable[[Page], Iterator[str]], ...] = (
    rule_changelog,
    rule_skill,
    rule_links,
    rule_describes,
    rule_cited_paths,
    rule_length,
)


def check_repository(root: Path) -> list[str]:
    """Returns the findings of every rule over every page."""
    return [issue for page in collect(root) for rule in K_RULES for issue in rule(page)]


def _line_limit(key: str) -> int:
    """Returns the most lines a page holds, 0 for one the sizes do not bind."""
    if key.startswith(K_UNSIZED):
        return 0
    if key == "README.md":
        return K_ROOT_README_LINES
    if key.startswith("docs/design/") and key != "docs/design/README.md":
        return K_DESIGN_LINES if K_DESIGN_DOCUMENT.match(key) else 0
    if key.startswith("docs/"):
        return K_MANUAL_LINES
    return K_MODULE_README_LINES if key.endswith("/README.md") else 0


def _entry_problem(
    line: str, previous: datetime.date | None
) -> tuple[str | None, datetime.date | None]:
    """Returns what is wrong with one changelog entry and the entry's date."""
    match = K_ENTRY.match(line)
    if not match:
        return "an entry is - <date> — <scope>: <Verb> <what> (<where>).", previous
    try:
        date = datetime.date.fromisoformat(match[1])
    except ValueError:
        return f"{match[1]} is not a date", previous
    if len(line) > K_ENTRY_LENGTH:
        return f"an entry is at most {K_ENTRY_LENGTH} characters", date
    if len(K_INLINE_CODE.findall(match[2])) > K_ENTRY_PLACES:
        return f"an entry names at most {K_ENTRY_PLACES} places", date
    if previous is not None and date > previous:
        return "entries are newest first", date
    return None, date


def _exists(root: Path, cited: str) -> bool:
    """Returns whether a cited path, or any match of a glob, is in the repository."""
    cited = normal_path(cited)
    if "*" in cited:
        return any(root.glob(cited))
    return (root / cited).exists()


def _issue(page: Page, line: int, rule: str, message: str) -> str:
    """Formats one finding of a page."""
    return format_finding(page.key, line, rule, message)
