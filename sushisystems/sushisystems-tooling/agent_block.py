# agent_block.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Writes the agent block into a repository's AGENTS.md and the @AGENTS.md line into its CLAUDE.md."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_map import K_MAP_PLACEHOLDER, skill_map  # noqa: E402

K_TEMPLATE = Path(__file__).resolve().with_name("CLAUDE_TEMPLATE.md")
K_BLOCK = re.compile(r"```\n(## Backlog and design.*?)```", re.DOTALL)
K_BLOCK_BEGIN = "<!-- agent-block:begin -->"
K_BLOCK_END = "<!-- agent-block:end -->"
K_MARKED = re.compile(re.escape(K_BLOCK_BEGIN) + r".*?" + re.escape(K_BLOCK_END), re.DOTALL)
K_HEADING = re.compile(r"^## .+$", re.MULTILINE)
K_AGENTS_LINE = "@AGENTS.md"


def claude_block(alias: str | None) -> str:
    """Returns the backlog and design block of the template, with the repository's CLI alias.

    A repository with no CLI gets the ``python -m sushicore`` form of the same commands.
    """
    found = K_BLOCK.search(K_TEMPLATE.read_text(encoding="utf-8"))
    if found is None:
        raise ValueError(f"{K_TEMPLATE.name} holds no block")
    block = found.group(1).replace(K_MAP_PLACEHOLDER, skill_map())
    if alias is None:
        return block.replace("<alias> backlog", "python -m sushicore.backlog").replace("<alias> design", "python -m sushicore.design")
    return block.replace("<alias>", alias)


def marked_block(alias: str | None) -> str:
    """Returns the block of the template between its begin and end markers."""
    return f"{K_BLOCK_BEGIN}\n{claude_block(alias).rstrip()}\n{K_BLOCK_END}"


def block_headings() -> list[str]:
    """Returns the ``##`` headings of the sections the template block owns, in their order."""
    return K_HEADING.findall(claude_block(None))


def without_block_sections(text: str) -> str:
    """Returns the text without each section whose heading the template block owns.

    A section runs from its heading to the next ``##`` heading or the end of the text.
    """
    kept = text
    for heading in block_headings():
        section = re.compile(rf"^{re.escape(heading)}\n.*?(?=^## |\Z)", re.DOTALL | re.MULTILINE)
        kept = section.sub("", kept)
    return text if kept == text else kept.rstrip("\n") + "\n"


def apply_to_agents(root: Path, alias: str | None) -> bool:
    """Writes the marked block into a repository's AGENTS.md; returns whether the file changed.

    A block already between the markers is replaced; a file without one loses each unmarked section
    the block owns, left by an older run, and gets the block appended.
    """
    path = root / "AGENTS.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    block = marked_block(alias)
    if K_MARKED.search(text):
        written = K_MARKED.sub(lambda _: block, text, count=1)
    else:
        kept = without_block_sections(text)
        written = (kept.rstrip("\n") + "\n\n" if kept.strip() else "") + block + "\n"
    if written == text:
        return False
    path.write_text(written, encoding="utf-8", newline="\n")
    return True


def block_is_current(root: Path, alias: str | None) -> bool:
    """Returns whether a repository's AGENTS.md holds the block this checkout writes today."""
    path = root / "AGENTS.md"
    return path.is_file() and marked_block(alias) in path.read_text(encoding="utf-8")


def apply_to_claude(root: Path) -> bool:
    """Adds the line ``@AGENTS.md`` to a repository's CLAUDE.md when it lacks it; returns whether it wrote.

    Each section the AGENTS.md block owns is dropped here, since the block holds it; every other
    line is kept.
    """
    path = root / "CLAUDE.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    kept = without_block_sections(text)
    if K_AGENTS_LINE not in (line.strip() for line in kept.splitlines()):
        kept = (kept.rstrip("\n") + "\n\n" if kept.strip() else "") + K_AGENTS_LINE + "\n"
    if kept == text:
        return False
    path.write_text(kept, encoding="utf-8", newline="\n")
    return True
