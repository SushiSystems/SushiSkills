# arm.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds one side of a comparison: the skills of a commit, a text under test, or neither."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from contamination.harness import Harness
from contamination.harness_table import K_KINDS
from contamination.provenance import K_FOLDER, K_REPOSITORY, describe_live_skills, resolve_commit
from contamination.skill_setup import export_setup

K_SKILLS = "skills"
K_NO_SKILLS = "none"
K_CANDIDATES = K_FOLDER / "candidates"
K_ARM_FORM = "NAME or NAME@COMMIT; NAME is skills, none or a file of candidates/ without its ending"


class ArmRefusedError(Exception):
    """Reports an arm that does not exist or that the harness cannot run."""


@dataclass(frozen=True, slots=True)
class Arm:
    """Holds what the sessions of one side are given, and the harness that runs them."""

    name: str
    skills_commit: str
    harness: Harness
    setup: Path | None
    candidate: str

    @property
    def label(self) -> str:
        """Returns the name with the commit, as a folder and a printed line carry it."""
        return f"{self.name}@{self.skills_commit[:9]}" if self.skills_commit else self.name


def _read_candidate(name: str) -> str:
    """Returns the text an arm adds to AGENTS.md; the two arms without one add nothing.

    Raises:
        ArmRefusedError: No candidate has this name.
    """
    if name in (K_SKILLS, K_NO_SKILLS):
        return ""
    page = K_CANDIDATES / f"{name}.md"
    if not page.is_file():
        raise ArmRefusedError(f"no arm {name}: {K_ARM_FORM}")
    return "\n" + page.read_text(encoding="utf-8")


def open_arm(text: str, options: argparse.Namespace, work: Path) -> Arm:
    """Returns the arm a command line names, its skills exported below the run's folder.

    Raises:
        ArmRefusedError: The arm does not exist, or the harness reads the owner's skills whatever it names.
        CommitUnknownError: The repository holds no such commit.
    """
    name, _, commit = text.partition("@")
    candidate = _read_candidate(name)
    kind = K_KINDS[options.harness]
    harness = kind.build(options, name != K_NO_SKILLS)
    if not kind.isolated:
        if name == K_NO_SKILLS or commit:
            raise ArmRefusedError(f"{options.harness} reads the installed skills; it cannot run {text}")
        return Arm(name, describe_live_skills(K_REPOSITORY), harness, None, candidate)
    if name == K_NO_SKILLS:
        return Arm(name, "", harness, None, candidate)
    found = resolve_commit(K_REPOSITORY, commit or "HEAD")
    folder = work / f"setup_{found[:9]}"
    setup = folder if folder.exists() else export_setup(K_REPOSITORY, found, folder)
    return Arm(name, found, harness, setup, candidate)
