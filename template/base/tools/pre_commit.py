# pre_commit.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs the check command on the staged copy, which is what the commit records."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

#: Git sets these for a hook; the check runs in a copy that is no clone, so it gets none.
K_GIT_VARIABLES = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")


def main(root: Path, arguments: list[str]) -> int:
    """Copies the staged files to a temporary folder, checks them there and returns the result."""
    if arguments:
        print("usage: python -m tools pre-commit", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "staged"
        exported = subprocess.run(
            ["git", "checkout-index", "--all", "--force", f"--prefix={copy.as_posix()}/"],
            cwd=root,
            check=False,
        )
        if exported.returncode != 0:
            print("could not copy the staged files", file=sys.stderr)
            return 1
        environment = {
            key: value for key, value in os.environ.items() if key not in K_GIT_VARIABLES
        }
        # A repository in the copy answers a checker that asks git which files exist or are ignored.
        subprocess.run(["git", "init", "--quiet"], cwd=copy, env=environment, check=True)
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        command = [sys.executable, "-m", "tools", "check", "--git-root", str(root.resolve())]
        return subprocess.run(command, cwd=copy, env=environment, check=False).returncode
