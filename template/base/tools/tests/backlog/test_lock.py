# test_lock.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the lock that lets one command at a time write the backlog."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.backlog.entry import BacklogError
from tools.backlog.lock import backlog_lock, lock_path

K_TEST_SIZE = "medium"


class BacklogLockTest(unittest.TestCase):
    """Tests backlog_lock."""

    def setUp(self) -> None:
        """Creates a repository folder of its own, and drops its lock file afterwards."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.addCleanup(lock_path(self.root).unlink, missing_ok=True)

    def test_second_holder_is_refused_until_the_first_is_done(self) -> None:
        """Raises while the lock is held and takes it once it is free."""
        with backlog_lock(self.root):
            with self.assertRaises(BacklogError), backlog_lock(self.root, wait_s=0.0):
                self.fail("both hold the lock")

        with backlog_lock(self.root, wait_s=0.0):
            pass
