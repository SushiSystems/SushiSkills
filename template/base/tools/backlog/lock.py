# lock.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Lets one command at a time read and rewrite the backlog of a repository."""

from __future__ import annotations

import contextlib
import hashlib
import sys
import tempfile
import time
from collections.abc import Iterator
from pathlib import Path
from typing import BinaryIO

from tools.backlog.entry import BacklogError

K_WAIT_S = 10.0
K_RETRY_S = 0.05


@contextlib.contextmanager
def backlog_lock(root: Path, wait_s: float = K_WAIT_S) -> Iterator[None]:
    """Holds the write lock of a repository's backlog, which the system frees if the process ends.

    Raises:
        BacklogError: another command still holds it after the wait.
    """
    with lock_path(root).open("ab") as file:
        deadline = time.monotonic() + wait_s
        while not _try_lock(file):
            if time.monotonic() > deadline:
                raise BacklogError("another command is writing the backlog; run this one again")
            time.sleep(K_RETRY_S)
        try:
            yield
        finally:
            _unlock(file)


def lock_path(root: Path) -> Path:
    """Returns the lock file of a repository, outside its tree."""
    name = hashlib.sha256(str(root.resolve()).encode("utf-8")).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / f"backlog-{name}.lock"


if sys.platform == "win32":
    import msvcrt

    def _try_lock(file: BinaryIO) -> bool:
        """Returns whether the lock on the first byte of the file was free, and takes it."""
        file.seek(0)
        try:
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return False
        return True

    def _unlock(file: BinaryIO) -> None:
        """Frees the lock."""
        file.seek(0)
        msvcrt.locking(file.fileno(), msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def _try_lock(file: BinaryIO) -> bool:
        """Returns whether the lock on the file was free, and takes it."""
        try:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False
        return True

    def _unlock(file: BinaryIO) -> None:
        """Frees the lock."""
        fcntl.flock(file, fcntl.LOCK_UN)
