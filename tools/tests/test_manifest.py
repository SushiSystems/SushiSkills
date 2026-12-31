# test_manifest.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the record of what init wrote into a repository."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))

from manifest import Manifest, digest, read_manifest, write_manifest  # noqa: E402

K_TEST_SIZE = "medium"


class ManifestTest(unittest.TestCase):
    """Tests digest, read_manifest and write_manifest."""

    def test_digest_is_the_same_for_both_line_endings(self) -> None:
        """A checkout with CRLF is no edit, and another text is one."""
        self.assertEqual(digest(b"a\nb\n"), digest(b"a\r\nb\r\n"))
        self.assertNotEqual(digest(b"a\nb\n"), digest(b"a\nc\n"))

    def test_written_manifest_reads_back(self) -> None:
        """Returns the commit, the languages and each digest, and None where there is no manifest."""
        manifest = Manifest("abc1234", ("python", "rust"), {"tools/a.py": "1", "skills/b.md": "2"})
        with tempfile.TemporaryDirectory() as folder:
            before = read_manifest(Path(folder))
            write_manifest(Path(folder), manifest)

            self.assertEqual((None, manifest), (before, read_manifest(Path(folder))))


if __name__ == "__main__":
    unittest.main()
