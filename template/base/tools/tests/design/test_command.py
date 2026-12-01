# test_command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests `python -m tools design` on a design folder (conformance rows C7 and C8)."""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.design.command import main

K_TEST_SIZE = "medium"
K_TOPIC = "# Audio\n\n**Status:** Open — P1 planned\n**Modules:** `source/audio`\n"


class DesignCommandTest(unittest.TestCase):
    """Runs the commands against one topic in a temporary repository."""

    def setUp(self) -> None:
        """Writes one topic."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "docs" / "design" / "AUDIO").mkdir(parents=True)
        topic = self.root / "docs" / "design" / "AUDIO" / "README.md"
        topic.write_text(K_TOPIC, encoding="utf-8")

    def run_command(self, *arguments: str) -> tuple[int, str]:
        """Runs one command and returns its exit code and output."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(self.root, list(arguments))
        return code, out.getvalue()

    def test_list_and_owner_answer_from_the_topics(self) -> None:
        """Lists the topic with its status and names it as owner of a file in its module."""
        self.assertEqual((0, "AUDIO: Open — P1 planned\n"), self.run_command("list"))
        self.assertEqual((0, "AUDIO\n"), self.run_command("owner", "source/audio/mix.py"))

    def test_check_fails_a_topic_without_its_sections(self) -> None:
        """Exits 1 and names the sections rule."""
        code, out = self.run_command("check")

        self.assertEqual((1, "rule_sections"), (code, out.split(": ")[1]))
