# check_docs_layout.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each page under docs/ sits in the tree and is reachable from docs/README.md."""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import list_files

K_DOCS = "docs"
K_INDEX = "docs/README.md"
K_REQUIRED = (
    "docs/README.md",
    "docs/CONTRIBUTING.md",
    "docs/DOCUMENTATION_STYLE_GUIDE.md",
    "docs/reference/CHANGELOG.md",
    "docs/reference/GLOSSARY.md",
    "docs/design/README.md",
)
K_BACKLOGS = ("docs/BACKLOG.md", "docs/backlog/README.md")
K_TOP_FILES = frozenset(
    {"README.md", "CONTRIBUTING.md", "DOCUMENTATION_STYLE_GUIDE.md", "BACKLOG.md"}
)
K_FOLDERS = frozenset(
    {
        "getting_started",
        "architecture",
        "guides",
        "reference",
        "backlog",
        "design",
        "agent",
        "archive",
    }
)
#: Folders whose pages need no link from the index.
K_UNLINKED_FOLDERS = ("docs/agent/", "docs/archive/", "docs/backlog/")
K_AGENT_FOLDER = re.compile(r"^\d{4}_\d{2}_\d{2}_[A-Z0-9_]+$")
K_AGENT_FILES = frozenset({"SPEC.md", "PLAN.md", "REPORT.md"})
K_PAGE_NAME = re.compile(r"^[A-Z0-9_]+\.md$")
K_LINK = re.compile(r"\]\(([^)\s]+)\)")
K_INLINE_CODE = re.compile(r"`[^`]*`")


def rule_required(keys: Sequence[str], root: Path) -> Iterator[str]:
    """Yields a finding for each page every repository carries that is missing."""
    present = set(keys)
    for key in K_REQUIRED:
        if key not in present:
            yield format_finding(key, 1, "rule_required", "every repository carries this page")
    if not present.intersection(K_BACKLOGS):
        yield format_finding(K_BACKLOGS[0], 1, "rule_required", "the backlog is missing")


def rule_tree(keys: Sequence[str], root: Path) -> Iterator[str]:
    """Yields a finding for each page outside the folders and names the tree allows."""
    for key in keys:
        problem = _tree_problem(key.split("/")[1:])
        if problem:
            yield format_finding(key, 1, "rule_tree", problem)


def rule_reachable(keys: Sequence[str], root: Path) -> Iterator[str]:
    """Yields a finding for each page no chain of links from docs/README.md reaches."""
    reached = _reached(root, set(keys))
    for key in keys:
        if key not in reached and not key.startswith(K_UNLINKED_FOLDERS):
            yield format_finding(key, 1, "rule_reachable", f"no link from {K_INDEX} reaches it")


K_RULES: tuple[Callable[[Sequence[str], Path], Iterator[str]], ...] = (
    rule_required,
    rule_tree,
    rule_reachable,
)


def check_docs_layout(root: Path) -> list[str]:
    """Returns the findings of every layout rule over the pages under docs/."""
    keys = [key for key in list_files(root, (".md",)) if key.startswith(K_DOCS + "/")]
    return [finding for rule in K_RULES for finding in rule(keys, root)]


def _tree_problem(parts: list[str]) -> str:
    """Returns what is wrong with a page's place under docs/, or an empty string."""
    if len(parts) == 1:
        return "" if parts[0] in K_TOP_FILES else f"{parts[0]} is not a page docs/ holds"
    if parts[0] not in K_FOLDERS:
        return f"docs/{parts[0]}/ is not a folder of the tree"
    if parts[0] == "agent":
        if not K_AGENT_FOLDER.match(parts[1]) or len(parts) != 3 or parts[2] not in K_AGENT_FILES:
            return "a work folder is docs/agent/YYYY_MM_DD_NAME/ holding SPEC, PLAN or REPORT"
        return ""
    if parts[0] == "design" and len(parts) == 2 and parts[1] != "README.md":
        return "docs/design/ holds README.md and one folder per topic"
    if not K_PAGE_NAME.match(parts[-1]):
        return f"{parts[-1]} is not UPPER_SNAKE_CASE.md"
    return ""


def _reached(root: Path, pages: set[str]) -> set[str]:
    """Returns the pages a chain of relative links from the index reaches."""
    reached: set[str] = set()
    waiting = [K_INDEX] if K_INDEX in pages else []
    while waiting:
        key = waiting.pop()
        if key in reached:
            continue
        reached.add(key)
        waiting.extend(target for target in _linked(root, key) if target in pages)
    return reached


def _linked(root: Path, key: str) -> Iterator[str]:
    """Yields the repository paths a page links to."""
    folder = os.path.dirname(key)
    text = K_INLINE_CODE.sub("", (root / key).read_text(encoding="utf-8"))
    for target in K_LINK.findall(text):
        if "://" in target or target.startswith(("#", "mailto:")):
            continue
        yield os.path.normpath(os.path.join(folder, target.split("#")[0])).replace("\\", "/")
