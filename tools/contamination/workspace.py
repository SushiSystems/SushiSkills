# workspace.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the folder one session works in."""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import final

K_LOGGER = logging.getLogger("sushiskills.contamination.workspace")
K_SECONDS = 30
#: What every repository under this standard gives an agent, whatever its harness.
K_INSTRUCTIONS = {
    "AGENTS.md": """# Agent instructions

Standard: sushiskills
Company layer: none

Load `sushiskills` before working here; it names the skill each task needs.

This repository has no command line. The owner runs the tests and the checks after your change
and commits it. There is no backlog and no design folder yet; a module's README holds what the
module is meant to be.
""",
    "CLAUDE.md": "@AGENTS.md\n",
}


@final
class Workspace:
    """Writes the files of a case and reads what a session made of them."""

    def __init__(self, folder: Path, files: Mapping[str, str], candidate: str = "") -> None:
        """Creates the folder with its files; a candidate is appended to AGENTS.md.

        An older folder at the same path is removed first.
        """
        self.folder = folder
        if folder.exists():
            shutil.rmtree(folder)
        instructions = {**K_INSTRUCTIONS, "AGENTS.md": K_INSTRUCTIONS["AGENTS.md"] + candidate}
        for path, text in {**instructions, **files}.items():
            target = folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")

    def read_snapshot(self) -> dict[str, str]:
        """Returns the text of every file by its path."""
        return {
            path.relative_to(self.folder).as_posix(): path.read_text(
                encoding="utf-8", errors="replace",
            )
            for path in sorted(self.folder.rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts
        }

    def accepts(self, script: str) -> bool:
        """Returns whether a script that checks the task ends without an error."""
        try:
            done = subprocess.run(
                [sys.executable, "-I", "-B", "-c", script],
                cwd=self.folder,
                capture_output=True,
                timeout=K_SECONDS,
                check=False,
            )
        except subprocess.TimeoutExpired:
            K_LOGGER.warning(
                "the check in %s ran past %s s and counts as failed", self.folder, K_SECONDS,
            )
            return False
        return done.returncode == 0
