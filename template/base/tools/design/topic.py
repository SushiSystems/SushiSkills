# topic.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the design topics, one docs/design/<TOPIC>/README.md each."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

K_DESIGN = "docs/design"
K_STATUS = "**Status:**"
K_ABOUT = "**About:**"
K_MODULES = "**Modules:**"
K_CODE = re.compile(r"`([^`]*)`")
K_FENCE = re.compile(r"^\s*(```|~~~)")


@dataclass(frozen=True, slots=True)
class Topic:
    """Holds one topic's name, its document's path and lines, and the fields read from them."""

    name: str
    key: str
    lines: tuple[str, ...]

    @property
    def status(self) -> str:
        """Returns the status line's text, empty when it has none."""
        return self._field(K_STATUS)

    @property
    def about(self) -> str:
        """Returns the About field, empty when it has none."""
        return self._field(K_ABOUT)

    @property
    def has_modules_line(self) -> bool:
        """Returns whether the document carries a Modules line."""
        return any(line.startswith(K_MODULES) for line in self.lines)

    @property
    def modules(self) -> tuple[str, ...]:
        """Returns the module paths the topic owns; `none` owns nothing."""
        text = self._field(K_MODULES)
        if text in ("", "none", "`none`"):
            return ()
        names = (K_CODE.sub(r"\1", part).strip().strip("/") for part in text.split(","))
        return tuple(name for name in names if name)

    @property
    def body(self) -> tuple[tuple[int, str], ...]:
        """Returns the number and text of each line outside fenced blocks."""
        kept, fenced = [], False
        for number, line in enumerate(self.lines, 1):
            if K_FENCE.match(line):
                fenced = not fenced
            elif not fenced:
                kept.append((number, line))
        return tuple(kept)

    def section(self, name: str) -> tuple[tuple[int, str], ...] | None:
        """Returns the heading and body lines of a `##` section, or None without it."""
        found: list[tuple[int, str]] | None = None
        for number, line in self.body:
            if line.startswith("## "):
                if found is not None:
                    break
                found = [(number, line)] if line[3:].strip() == name else None
            elif found is not None:
                found.append((number, line))
        return None if found is None else tuple(found)

    def line_of(self, prefix: str) -> int:
        """Returns the number of the first line starting with a prefix, or 1."""
        return next((n for n, line in enumerate(self.lines, 1) if line.startswith(prefix)), 1)

    def _field(self, prefix: str) -> str:
        """Returns the text after a field's name on its line."""
        for line in self.lines:
            if line.startswith(prefix):
                return line[len(prefix) :].strip()
        return ""


def read_topics(root: Path) -> list[Topic]:
    """Returns every topic, by name."""
    folder = root / K_DESIGN
    if not folder.is_dir():
        return []
    return [
        Topic(
            path.parent.name,
            path.relative_to(root).as_posix(),
            tuple(path.read_text(encoding="utf-8").splitlines()),
        )
        for path in sorted(folder.glob("*/README.md"))
    ]


def owner_of(topics: list[Topic], path: str) -> Topic | None:
    """Returns the topic naming the deepest module that holds the path, if any does."""
    wanted = path.strip().strip("/").replace("\\", "/")
    best: tuple[int, Topic] | None = None
    for topic in topics:
        for module in topic.modules:
            holds = wanted == module or wanted.startswith(module + "/")
            if holds and (best is None or len(module) > best[0]):
                best = (len(module), topic)
    return best[1] if best else None
