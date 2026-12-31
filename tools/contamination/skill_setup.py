# skill_setup.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Exports what this repository gave a session at one commit, as the .claude folder of a project.

A harness finds a CLAUDE.md or not by where the folder lies: it takes one from each folder above, and
none from a session's scratchpad. So the setup turns that search off, and its hooks print the texts.
"""

from __future__ import annotations

import io
import json
import subprocess
import tarfile
from pathlib import Path, PurePosixPath

from contamination.provenance import K_GIVEN

K_SKILL_ROOTS = ("skills", "sushisystems")
K_INSTRUCTIONS = "claude/CLAUDE.md"
#: The texts each hook event prints, in order: files of the setup, and the project's own AGENTS.md.
K_HOOKS = {
    "SessionStart": ("hooks/CLAUDE.md", "$CLAUDE_PROJECT_DIR/AGENTS.md", "hooks/session_start.txt"),
    "UserPromptSubmit": ("hooks/prompt_submit.txt",),
}
K_REMINDERS = ("session_start.txt", "prompt_submit.txt")


def _place(name: str) -> str | None:
    """Returns where an exported file goes below the setup, or None for one no session sees."""
    path = PurePosixPath(name)
    if path.parts[0] in K_SKILL_ROOTS and len(path.parts) > 2:
        return PurePosixPath("skills", *path.parts[1:]).as_posix()
    if name == K_INSTRUCTIONS or path.name in K_REMINDERS:
        return f"hooks/{path.name}"
    return None


def _find_text(folder: Path, name: str) -> str:
    """Returns the path a hook prints: below the setup, unless it names the project."""
    return name if name.startswith("$") else (folder / name).as_posix()


def _build_settings(folder: Path) -> str:
    """Returns project settings whose hooks print the instructions and the reminders."""
    hooks = {
        event: [{"hooks": [{"type": "command", "command": f'cat "{_find_text(folder, name)}"'} for name in names]}]
        for event, names in K_HOOKS.items()
    }
    return json.dumps({"claudeMdExcludes": ["**/CLAUDE.md"], "hooks": hooks}, indent=2) + "\n"


def export_setup(repository: Path, commit: str, folder: Path) -> Path:
    """Writes the skills, the instructions and the hooks of a commit into a new folder and returns it.

    Raises:
        subprocess.CalledProcessError: git could not read the commit.
    """
    command = ["git", "archive", "--format=tar", commit, *K_GIVEN]
    packed = subprocess.run(command, cwd=repository, capture_output=True, check=True).stdout
    folder.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(packed)) as archive:
        for member in archive:
            place = _place(member.name) if member.isfile() else None
            data = archive.extractfile(member) if place else None
            if place and data:
                target = folder / place
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data.read())
    (folder / "settings.json").write_text(_build_settings(folder), encoding="utf-8", newline="\n")
    return folder
