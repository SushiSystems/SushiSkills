# commit_base.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Finds the commit a change is judged against: the one being made, and the list it may not grow."""

from __future__ import annotations

import time
from collections.abc import Mapping
from pathlib import Path

from tools.git_runner import git, git_paths

K_HEAD = "HEAD"
K_PARENT = "HEAD^"
#: Where the remote's copy of the work is, the nearest first.
K_PUBLISHED = ("@{upstream}", "origin/HEAD", "origin/main")
#: A new commit made within this time of HEAD carries HEAD's author date, as an amend does.
K_AMEND_MIN_AGE_S = 2


def is_merging(root: Path) -> bool:
    """Returns whether a merge is in progress, whose commit brings changes judged before."""
    return git(root, "rev-parse", "--quiet", "--verify", "MERGE_HEAD") is not None


def is_amend(root: Path, environment: Mapping[str, str], now: float | None = None) -> bool:
    """Returns whether the commit being made replaces HEAD.

    Git gives the hook of an amend HEAD's author date. An amend with a new date shows as a commit
    that stages nothing.
    """
    head = (git(root, "log", "-1", "--format=%ad", "--date=raw", K_HEAD) or "").strip()
    if not head:
        return False
    if not git_paths(root, "diff", "--cached", "--name-only", K_HEAD):
        return True
    given = environment.get("GIT_AUTHOR_DATE", "").lstrip("@")
    age_s = (time.time() if now is None else now) - int(head.split()[0])
    return given == head and age_s > K_AMEND_MIN_AGE_S


def commit_base(root: Path, environment: Mapping[str, str]) -> str:
    """Returns the commit the staged change is compared with, or the empty tree when it is the first."""
    wanted = K_PARENT if is_amend(root, environment) else K_HEAD
    if git(root, "rev-parse", "--quiet", "--verify", wanted) is not None:
        return wanted
    return (git(root, "hash-object", "-t", "tree", "--stdin", stdin="") or "").strip()


def earlier_commits(root: Path) -> tuple[str, ...]:
    """Returns the commits a list that only shrinks is compared with.

    They are HEAD, its parent, and the last commit the remote holds, the ones git knows.
    """
    published = next(
        (base for name in K_PUBLISHED if (base := git(root, "merge-base", K_HEAD, name))), ""
    )
    return tuple(name for name in (K_HEAD, K_PARENT, published.strip()) if name)
