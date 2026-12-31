# check_skill_budget.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that every SKILL.md holds no more words than its budget, and its description no more characters.

Usage: python tools/skills/check_skill_budget.py [repository root] [--report] [--rule NAME]
"""

from __future__ import annotations

import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sushicore.tools.checking.checker import Checker, Issue, run  # noqa: E402
from sushicore.tools.checking.ignored_paths import drop_ignored  # noqa: E402
from sushicore.tools.checking.source_file import SourceFile, read_files  # noqa: E402

from sushicore.tools import repo_settings as settings  # noqa: E402

#: The most words a SKILL.md body may hold, front matter left out.
K_WORD_BUDGET = 800
#: The most words of the root skill, which every session reads: the owner's ruling of 2026-12-31.
K_ROOT_WORD_BUDGET = 500
K_ROOT_SKILL = "skills/sushiskills/SKILL.md"
#: The most characters of a description, which the skill format allows.
K_DESCRIPTION_BUDGET = 1024
K_DESCRIPTION = "description:"
K_SKILL_FILE = "SKILL.md"
#: Folders whose skills belong to someone else and are not held to the budget.
K_FOREIGN_FOLDERS = ("third_party",)
K_FRONT_MATTER_MARK = "---"
#: Skills over the budget, each held to the count it had when the budget arrived; a ceiling only falls.
K_CEILINGS: dict[str, int] = getattr(settings, "K_SKILL_WORD_CEILINGS", {})


def _split(text: str) -> tuple[list[str], str]:
    """Returns the front matter lines of a skill file, none without both its marks, and the text after them."""
    lines = text.splitlines()
    if lines and lines[0].strip() == K_FRONT_MATTER_MARK:
        for number, line in enumerate(lines[1:], start=1):
            if line.strip() == K_FRONT_MATTER_MARK:
                return lines[1:number], "\n".join(lines[number + 1:])
    return [], text


@dataclass(frozen=True, slots=True)
class Skill:
    """Holds a skill file and its path from the repository root, as K_CEILINGS names it."""

    source: SourceFile
    key: str


def _key(path: Path) -> str:
    """Returns the path of a skill file from the repository root that holds it, read from the disk."""
    resolved = path.resolve()
    for folder in resolved.parents:
        if (folder / ".git").exists():
            return resolved.relative_to(folder).as_posix()
    return path.as_posix()


def _budget(key: str) -> int:
    """Returns the most words the skill at a path holds."""
    return K_ROOT_WORD_BUDGET if key == K_ROOT_SKILL else K_WORD_BUDGET


def rule_word_budget(skill: Skill) -> Iterator[Issue]:
    """Yields an issue when a skill body holds more words than its ceiling, or its budget without one."""
    words = len(_split(skill.source.text)[1].split())
    limit = K_CEILINGS.get(skill.key, _budget(skill.key))
    if words > limit:
        yield Issue(skill.source.path, 1, f"{words} words, limit {limit}; move detail to references/ or cut it")


def rule_description_length(skill: Skill) -> Iterator[Issue]:
    """Yields an issue when a description holds more characters than a harness reads."""
    for number, line in enumerate(_split(skill.source.text)[0], start=2):
        count = len(line.removeprefix(K_DESCRIPTION).strip())
        if line.startswith(K_DESCRIPTION) and count > K_DESCRIPTION_BUDGET:
            yield Issue(skill.source.path, number, f"{count} characters, limit {K_DESCRIPTION_BUDGET}; name the situation only")


def rule_ceiling_follows(skill: Skill) -> Iterator[Issue]:
    """Yields an issue when a skill has shrunk below its ceiling and the ceiling was not lowered."""
    ceiling = K_CEILINGS.get(skill.key)
    if ceiling is None:
        return
    words = len(_split(skill.source.text)[1].split())
    if words <= _budget(skill.key):
        yield Issue(skill.source.path, 1, f"{words} words, within budget; remove its K_SKILL_WORD_CEILINGS entry")
    elif words < ceiling:
        yield Issue(skill.source.path, 1, f"{words} words, ceiling {ceiling}; lower K_SKILL_WORD_CEILINGS to {words}")


def _read_paths(root: Path) -> list[Path]:
    """Returns the SKILL.md files under one root, outside the foreign folders, that git does not ignore."""
    found = [
        path for path in sorted(root.rglob(K_SKILL_FILE))
        if not any(part in K_FOREIGN_FOLDERS for part in path.relative_to(root).parts)
    ]
    return drop_ignored(root, found)


def collect(paths: list[Path]) -> Iterable[Skill]:
    """Returns each skill file under the given roots, or each given skill file, with its key."""
    found: list[Path] = []
    for path in paths:
        found.extend(_read_paths(path) if path.is_dir() else [path])
    return [Skill(source, _key(source.path)) for source in read_files(found, lambda _: True)]


K_CHECKER = Checker(
    description="Checks that every SKILL.md stays within the skill word budget.",
    collect=collect,
    rules={
        "rule_word_budget": rule_word_budget,
        "rule_description_length": rule_description_length,
        "rule_ceiling_follows": rule_ceiling_follows,
    },
)

if __name__ == "__main__":
    sys.exit(run(K_CHECKER))
