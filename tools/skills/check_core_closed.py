# check_core_closed.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that the skills init copies cite nothing the new repository lacks.

Usage: python tools/skills/check_core_closed.py [repository root]
"""

from __future__ import annotations

import re
import sys
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))

import init_repository  # noqa: E402

#: Words that only mean something where a company's tooling exists.
K_COMPANY = re.compile(r"<cli>|sushicore|sushisystems-[a-z-]+|SushiLog|SushiHub")
K_SCRIPT = re.compile(r"\b(check_[a-z_]+\.py|[a-z_]+_license_block\.py)\b")
K_SKILL_NAME = re.compile(r"`([a-z]+(?:-[a-z]+)+|[a-z]+)`")


@dataclass(frozen=True, slots=True)
class Line:
    """Holds one line of a copied skill and what the new repository contains."""

    path: str
    number: int
    text: str
    present_skills: frozenset[str]
    all_skills: frozenset[str]
    present_files: frozenset[str]


def rule_company_term(line: Line) -> Iterator[str]:
    """Yields a term that needs a company's tooling."""
    for match in K_COMPANY.finditer(line.text):
        yield f"company term {match[0]}"


def rule_missing_script(line: Line) -> Iterator[str]:
    """Yields a named script the new repository does not hold."""
    for match in K_SCRIPT.finditer(line.text):
        if match[1] not in line.present_files:
            yield f"script {match[1]} is not in the new repository"


def rule_missing_skill(line: Line) -> Iterator[str]:
    """Yields a cited skill that is not copied."""
    for match in K_SKILL_NAME.finditer(line.text):
        name = match[1]
        if name in line.all_skills and name not in line.present_skills:
            yield f"skill {name} is not copied"


K_RULES: dict[str, Callable[[Line], Iterator[str]]] = {
    "rule_company_term": rule_company_term,
    "rule_missing_script": rule_missing_script,
    "rule_missing_skill": rule_missing_skill,
}


def collect(source: Path, languages: tuple[str, ...]) -> Iterator[Line]:
    """Yields every line of the skills a repository with these languages receives."""
    request = init_repository.Request(
        Path(tempfile.gettempdir()) / "closure",
        "closure",
        languages,
        False,
        False,
    )
    files = init_repository.plan(request)
    present = frozenset(
        key.split("/")[1] for key in files if key.endswith("/SKILL.md")
    )
    every = frozenset(path.parent.name for path in source.glob("skills/*/SKILL.md"))
    names = frozenset(key.rsplit("/", 1)[-1] for key in files)
    for key, data in sorted(files.items()):
        if not key.startswith("skills/") or not key.endswith(".md"):
            continue
        # The humanizer research pages quote outside works and cite no repository fact.
        if "/research/" in key:
            continue
        for number, text in enumerate(data.decode("utf-8").splitlines(), start=1):
            if text.startswith("> Changed from SushiSkills"):
                continue
            yield Line(key, number, text, present, every, names)


def check(source: Path) -> list[str]:
    """Returns the findings for each single language and for none."""
    choices = [(), *((language,) for language in init_repository.languages_available())]
    found = {
        f"{line.path}:{line.number}: {name}: {message}"
        for languages in choices
        for line in collect(source, languages)
        for name, rule in K_RULES.items()
        for message in rule(line)
    }
    return sorted(found)


def main() -> int:
    """Prints each finding and returns 1 when there is one."""
    issues = check(init_repository.K_SOURCE)
    for issue in issues:
        print(issue)
    print(f"{len(issues)} findings")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
