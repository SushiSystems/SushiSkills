# test_check_text_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that a file no check can read is named, and does not end the run."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check_text_files import check_text_files
from tools.text_files import read_text

K_TEST_SIZE = "medium"


class TextFilesTest(unittest.TestCase):
    """Tests check_text_files and read_text."""

    def setUp(self) -> None:
        """Creates an empty repository folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_each_unreadable_file_is_named_with_its_line(self) -> None:
        """Reports a byte outside UTF-8 and a syntax error, and nothing of a sound file."""
        (self.root / "a.md").write_bytes(b"one\ntwo \xfc\n")
        (self.root / "b.py").write_bytes(b"x = 1\ny = (\n")
        (self.root / "c.py").write_bytes(b"\xef\xbb\xbfx = 1\n")

        heads = [":".join(finding.split(":")[:3]) for finding in check_text_files(self.root)]

        self.assertEqual(["a.md:2: rule_utf8", "b.py:2: rule_python_syntax"], heads)

    def test_text_is_read_without_its_mark_and_past_a_bad_byte(self) -> None:
        """Returns the rest of the text, with U+FFFD in the byte's place."""
        path = self.root / "a.md"
        path.write_bytes(b"\xef\xbb\xbfone\r\ntw\xfc\n")

        self.assertEqual("one\ntw\ufffd\n", read_text(path))
