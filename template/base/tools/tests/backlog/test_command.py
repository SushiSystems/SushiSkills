# test_command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests `python -m tools backlog` on a backlog file (conformance rows C3, C4 and C5)."""

from __future__ import annotations

import contextlib
import datetime
import io
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from tools.backlog.command import main
from tools.backlog.lock import lock_path

K_TEST_SIZE = "medium"
K_TODAY = datetime.date(2026, 12, 1)
K_EMPTY = (
    "# Backlog\n\nNext ID: B-1\n\n"
    "| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
)


class BacklogCommandTest(unittest.TestCase):
    """Runs the commands against a backlog in a temporary repository."""

    def setUp(self) -> None:
        """Writes an empty backlog."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.addCleanup(lock_path(self.root).unlink, missing_ok=True)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "BACKLOG.md").write_text(K_EMPTY, encoding="utf-8")

    def run_command(self, *arguments: str, allowed: bool = True) -> tuple[int, str]:
        """Runs one command, answering for the owner, and returns its exit code and output."""
        return self.run_asking(lambda question: allowed, *arguments)

    def run_asking(self, ask: Callable[[str], bool], *arguments: str) -> tuple[int, str]:
        """Runs one command with an answer of its own and returns its exit code and output."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = main(self.root, list(arguments), K_TODAY, ask=ask)
        return code, out.getvalue()

    def test_added_entry_is_found_by_here_on_its_source(self) -> None:
        """Prints the new ID, then lists the entry on a file inside its Source."""
        added = self.run_command(
            "add",
            "--priority",
            "P2",
            "--title",
            "Fix x",
            "--done-when",
            "x passes",
            "--source",
            "`src/`",
        )

        found = self.run_command("here", "src/x.py")

        self.assertEqual((0, "B-1\n"), added)
        self.assertEqual((0, "B-1 P2 open 0d: Fix x\n"), found)

    def test_closed_entry_leaves_the_file_and_prints_its_line(self) -> None:
        """Deletes the row, keeps the next number and prints the changelog line."""
        self.run_command("add", "--priority", "P1", "--title", "Fix y", "--done-when", "y passes")

        closed = self.run_command("close", "B-1", "--commit", "abc1234")

        text = (self.root / "docs" / "BACKLOG.md").read_text(encoding="utf-8")
        self.assertEqual((0, "- 2026-12-01 — repository: Fix y (B-1, abc1234).\n"), closed)
        self.assertEqual(K_EMPTY.replace("B-1", "B-2"), text)

    def test_p3_entry_the_owner_refuses_is_not_written(self) -> None:
        """Exits 1 and leaves the file as it was."""
        code, _ = self.run_command(
            "add", "--priority", "P3", "--title", "Tidy", "--done-when", "tidy", allowed=False
        )

        text = (self.root / "docs" / "BACKLOG.md").read_text(encoding="utf-8")
        self.assertEqual((1, K_EMPTY), (code, text))

    def test_priority_the_owner_refuses_is_not_set(self) -> None:
        """Keeps a P1 entry as it was when it may not become a P3."""
        self.run_command("add", "--priority", "P1", "--title", "Fix w", "--done-when", "w passes")

        code, _ = self.run_command("set", "B-1", "Pri", "P3", allowed=False)

        _, shown = self.run_command("show", "B-1")
        self.assertEqual((1, True), (code, "Pri: P1" in shown))

    def test_entry_written_while_the_owner_answers_is_kept(self) -> None:
        """Changes the priority of B-1 and keeps the B-2 another command added meanwhile."""
        self.run_command("add", "--priority", "P1", "--title", "Fix w", "--done-when", "w passes")

        def answer(question: str) -> bool:
            self.run_command("add", "--priority", "P0", "--title", "Fix v", "--done-when", "v runs")
            return True

        self.run_asking(answer, "set", "B-1", "Pri", "P3")

        _, listed = self.run_command("list")
        self.assertEqual("B-1 P3 open 0d: Fix w\nB-2 P0 open 0d: Fix v\n", listed)

    def test_owners_words_are_kept_with_the_entry(self) -> None:
        """Opens a P2 without a question and writes who allowed it into Origin."""
        words = ("--approved", "yes, open it")
        entry = ("--priority", "P2", "--title", "Fix x", "--done-when", "x passes")

        code, _ = self.run_command("add", *entry, *words, allowed=False)

        _, shown = self.run_command("show", "B-1")
        self.assertEqual((0, True), (code, "Origin: approved: yes, open it\n" in shown))

    def test_check_reports_a_late_entry_and_passes(self) -> None:
        """Exits 0 and names the entry past its limit."""
        self.run_command("add", "--priority", "P0", "--title", "Fix z", "--done-when", "z passes")

        code, out = main_on_day(self.root, datetime.date(2026, 12, 4))

        self.assertEqual((0, "late: B-1 P0 open 3d: Fix z\n"), (code, out))

    def test_check_names_a_late_entry_beside_a_finding(self) -> None:
        """Exits 1 for the finding and still names the entry past its limit."""
        self.run_command("add", "--priority", "P0", "--title", "Fix z", "--done-when", "z passes")
        page = self.root / "docs" / "BACKLOG.md"
        page.write_text(page.read_text(encoding="utf-8").replace("z passes", ""), encoding="utf-8")

        code, out = main_on_day(self.root, datetime.date(2026, 12, 4))

        self.assertEqual(1, code)
        self.assertIn("late: B-1 P0 open 3d: Fix z\n", out)


def main_on_day(root: Path, today: datetime.date) -> tuple[int, str]:
    """Runs the check on a given day and returns its exit code and output."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(root, ["check"], today)
    return code, out.getvalue()
