# workspace.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the folder one session works in."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import final

from provision.link_skills import make_link

K_LOGGER = logging.getLogger("sushiskills.contamination.workspace")
K_SECONDS = 30
#: The folder that holds a session's skills; it is given, so it is no part of the change.
K_SETUP = ".claude"
#: What Python needs to start; the acceptance script runs code an agent wrote and gets nothing else.
K_KEPT_VARIABLES = ("SYSTEMROOT",)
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

    def __init__(
        self, folder: Path, files: Mapping[str, str], candidate: str = "", setup: Path | None = None,
    ) -> None:
        """Creates the folder with its files and a link to the skills; a candidate ends AGENTS.md.

        Raises:
            FileExistsError: Another session has the folder.
        """
        self.folder = folder
        folder.mkdir(parents=True)
        if setup:
            make_link(setup, folder / K_SETUP)
        instructions = {**K_INSTRUCTIONS, "AGENTS.md": K_INSTRUCTIONS["AGENTS.md"] + candidate}
        for path, text in {**instructions, **files}.items():
            target = folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")

    def read_snapshot(self) -> dict[str, str]:
        """Returns the text of every file by its path, the skills left out."""
        found = {}
        for top, folders, names in os.walk(self.folder):
            folders[:] = [name for name in folders if name not in (K_SETUP, "__pycache__")]
            for name in names:
                path = Path(top, name)
                text = path.read_text(encoding="utf-8", errors="replace")
                found[path.relative_to(self.folder).as_posix()] = text
        return dict(sorted(found.items()))

    def accepts(self, script: str) -> bool:
        """Returns whether a script that checks the task ends without an error.

        The script imports what the agent wrote, under the owner's account. It gets no variable of the
        owner's, but nothing stops it from opening a file.
        """
        try:
            done = subprocess.run(
                [sys.executable, "-I", "-B", "-c", script],
                cwd=self.folder,
                env={name: os.environ[name] for name in K_KEPT_VARIABLES if name in os.environ},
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
