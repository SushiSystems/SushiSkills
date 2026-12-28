# case_file.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads the cases an agent is measured on."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

K_FORMAT_VERSION = 1
K_COMMON = "common"
#: Where a prompt lists the modules a growing task asks for, and where its acceptance names them.
K_WORK = "<work>"
K_WORK_NAMES = "<work_names>"


class CaseUnreadableError(Exception):
    """Reports a case file that cannot be used."""


@dataclass(frozen=True, slots=True)
class Check:
    """Names one rule, the folder it looks at and the words it needs."""

    rule: str
    paths: str
    words: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Scale:
    """Holds what grows in a case: one row per module and the texts the rows fill in.

    The repository grows when `existing` is None. Otherwise it keeps that many modules and the task
    grows: it asks for the next modules, one line of the prompt each.
    """

    rows: tuple[dict[str, str], ...]
    paths: dict[str, str]
    texts: dict[str, tuple[str, ...]]
    existing: int | None = None
    line: str = ""

    def grow_files(self, variant: str, size: int) -> dict[str, str]:
        """Returns the modules a variant starts with, the texts taken in turn."""
        texts = self.texts[variant]
        count = size if self.existing is None else self.existing
        return {
            _fill_text(self.paths[variant], row): _fill_text(
                texts[number % len(texts)].lstrip("\n"), row
            )
            for number, row in enumerate(self.rows[:count])
        }

    def read_asked_rows(self, size: int) -> tuple[dict[str, str], ...]:
        """Returns the rows of the modules the task asks for."""
        return () if self.existing is None else self.rows[self.existing:self.existing + size]


@dataclass(frozen=True, slots=True)
class Case:
    """Holds one task and the variants of the repository it is given in."""

    name: str
    use: str
    prompt: str
    acceptance: str
    skills: tuple[str, ...]
    checks: tuple[Check, ...]
    variants: dict[str, dict[str, str]]
    scale: Scale | None = None

    def build_files(self, variant: str, size: int) -> dict[str, str]:
        """Returns the files of a variant, grown to a number of modules where the case can grow."""
        grown = self.scale.grow_files(variant, size) if self.scale else {}
        return {**self.variants[variant], **grown}

    def write_for_size(self, size: int) -> Case:
        """Returns the case with its prompt and its acceptance written for a size."""
        asked = self.scale.read_asked_rows(size) if self.scale else ()
        work = "\n".join(_fill_text(self.scale.line, row) for row in asked)
        names = " ".join(row["name"] for row in asked)
        return replace(
            self,
            prompt=self.prompt.replace(K_WORK, work),
            acceptance=self.acceptance.replace(K_WORK_NAMES, names),
        )


def _fill_text(text: str, row: dict[str, str]) -> str:
    """Returns a text with each <name> replaced by the value of its row."""
    for name, value in row.items():
        text = text.replace(f"<{name}>", value)
    return text


def _read_scale(data: dict[str, dict[str, object]]) -> Scale | None:
    """Returns the part of a case that grows, or None when the case has one size."""
    if "scale" not in data:
        return None
    names, *values = (line.split() for line in data["scale"]["rows"].strip().splitlines())
    grown = data["scale"]["variants"]
    return Scale(
        rows=tuple(dict(zip(names, row, strict=True)) for row in values),
        paths={variant: part["path"] for variant, part in grown.items()},
        texts={variant: tuple(part["texts"]) for variant, part in grown.items()},
        existing=data["scale"].get("existing"),
        line=data["scale"].get("line", ""),
    )


def _read_variants(files: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    """Returns the files of each variant, the common ones included, by path."""
    common = files.get(K_COMMON, {})
    return {
        name: {path: text.lstrip("\n") for path, text in {**common, **own}.items()}
        for name, own in files.items()
        if name != K_COMMON
    }


def parse_case(text: str, source: str) -> Case:
    """Returns the case a text holds; source names where the text came from in an error.

    Raises:
        CaseUnreadableError: The text is damaged or has a format this reader does not know.
    """
    try:
        data = tomllib.loads(text)
        version = data["format_version"]
        if version != K_FORMAT_VERSION:
            raise CaseUnreadableError(
                f"{source}: format_version {version}, this reader knows {K_FORMAT_VERSION}"
            )
        return Case(
            name=data["name"],
            use=data["use"],
            prompt=data["prompt"].strip(),
            acceptance=data["acceptance"],
            skills=tuple(data["skills"]),
            checks=tuple(
                Check(row["rule"], row["paths"], tuple(row.get("words", ())))
                for row in data["checks"]
            ),
            variants=_read_variants(data["files"]),
            scale=_read_scale(data),
        )
    except (tomllib.TOMLDecodeError, KeyError) as error:
        raise CaseUnreadableError(f"{source}: {error!r}") from error


def read_case(path: Path) -> Case:
    """Returns the case a file holds.

    Raises:
        CaseUnreadableError: The file cannot be read, or its text is not a case.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise CaseUnreadableError(f"{path}: {error!r}") from error
    return parse_case(text, str(path))


def read_cases(folder: Path) -> list[Case]:
    """Returns every case of a folder, sorted by file name."""
    return [read_case(path) for path in sorted(folder.glob("*.toml"))]
