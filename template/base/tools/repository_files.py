# repository_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Lists the files of the repository that the checkers read."""

from __future__ import annotations

import posixpath
import subprocess
from pathlib import Path

from tools.settings import read_list

# A project adds its own with `exclude` in tools/steps.toml.
K_FOREIGN_FOLDERS = frozenset(
    {".git", ".venv", "build", "node_modules", "target", "third_party"}
)


def list_files(root: Path, suffixes: tuple[str, ...]) -> list[str]:
    """Returns the paths, from the root, of unignored files with a suffix, foreign folders out."""
    foreign = K_FOREIGN_FOLDERS | frozenset(read_list(root, "exclude"))
    return [
        key
        for key in _candidate_keys(root)
        if key.endswith(suffixes)
        and not foreign.intersection(key.split("/")[:-1])
        and (root / key).is_file()
    ]


def normal_path(text: str) -> str:
    """Returns a path as git writes it: forward slashes, no `./` before and no `/` after.

    The root itself is an empty string.
    """
    path = posixpath.normpath(text.strip().replace("\\", "/")).strip("/") if text.strip() else ""
    return "" if path == "." else path


def is_under(key: str, folder: str) -> bool:
    """Returns whether a path is the folder or lies inside it."""
    folder = normal_path(folder)
    return folder == "" or key == folder or key.startswith(folder + "/")


def _candidate_keys(root: Path) -> list[str]:
    """Returns the paths git does not ignore, or every file outside a git repository."""
    command = ["git", "ls-files", "-z", "-co", "--exclude-standard"]
    if (root / ".git").exists():
        done = subprocess.run(command, cwd=root, capture_output=True, check=True)
        return sorted(key for key in done.stdout.decode("utf-8").split("\0") if key)
    return sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
