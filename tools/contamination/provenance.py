# provenance.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Says where a record comes from: which run, which commit of the skills, which rules and cases."""

from __future__ import annotations

import datetime
import hashlib
import secrets
import subprocess
from collections.abc import Iterable
from pathlib import Path

K_REPOSITORY = Path(__file__).resolve().parents[2]
K_FOLDER = Path(__file__).resolve().parent
K_CASES = K_FOLDER / "cases"
#: The folders of this repository that reach a session.
K_GIVEN = ("skills", "sushisystems", "claude")
#: What judges a session, or is given to it, whatever the skills say; its digest separates results.
K_JUDGES = (K_FOLDER / "breach_rules.py", K_FOLDER / "workspace.py", K_CASES)


class CommitUnknownError(Exception):
    """Reports a commit this repository does not hold."""


def _git(repository: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """Returns the finished git command, run in a repository."""
    command = ["git", *arguments]
    return subprocess.run(command, cwd=repository, capture_output=True, encoding="utf-8", check=False)


def name_run() -> str:
    """Returns the name of a run that starts now, its time in UTC and four digits against a second one."""
    return f"{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%SZ}_{secrets.token_hex(2)}"


def resolve_commit(repository: Path, name: str) -> str:
    """Returns the full hash of a commit.

    Raises:
        CommitUnknownError: The repository holds no commit of this name.
    """
    done = _git(repository, "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}")
    if done.returncode:
        raise CommitUnknownError(f"{repository} holds no commit {name}")
    return done.stdout.strip()


def describe_live_skills(repository: Path) -> str:
    """Returns the commit a checkout stands at, marked when what it gives a session was edited since."""
    edited = _git(repository, "status", "--porcelain", "--", *K_GIVEN).stdout
    return resolve_commit(repository, "HEAD") + ("+edited" if edited.strip() else "")


def read_repository_state(repository: Path) -> str:
    """Returns every changed or new file of a repository, one per line.

    Raises:
        subprocess.CalledProcessError: git could not read the repository.
    """
    done = _git(repository, "status", "--porcelain", "--untracked-files=all")
    done.check_returncode()
    return done.stdout


def compute_digest(places: Iterable[Path] = K_JUDGES) -> str:
    """Returns twelve digits that change when a file, or a file of a folder, among the places does."""
    digest = hashlib.sha256()
    for place in places:
        files = sorted(place.rglob("*")) if place.is_dir() else [place]
        for path in files:
            if path.is_file() and "__pycache__" not in path.parts:
                digest.update(path.name.encode())
                digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()[:12]
