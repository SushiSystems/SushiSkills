# test_owned_files.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests what an update replaces and deletes in another repository, and what it leaves alone."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))

from manifest import digest  # noqa: E402
from owned_files import InitError, replace_owned, write_files  # noqa: E402

K_TEST_SIZE = "medium"
K_OLD = {"tools/a.py": b"a = 1\n", "tools/gone.py": b"g = 1\n", "tools/steps.toml": b"s = 1\n"}
K_NEW = {"tools/a.py": b"a = 2\n", "tools/new.py": b"n = 1\n", "tools/steps.toml": b"s = 2\n"}
#: What init recorded of the old files: the project's own steps.toml is not in it.
K_RECORDED = {key: digest(K_OLD[key]) for key in ("tools/a.py", "tools/gone.py")}


class OwnedFilesTest(unittest.TestCase):
    """Runs replace_owned on a repository that holds the old files."""

    def setUp(self) -> None:
        """Writes the old files into a target that has a folder beside it."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.outside = Path(folder.name)
        self.target = self.outside / "target"
        write_files(self.target, K_OLD)

    def held(self) -> dict[str, bytes]:
        """Returns every file of the target."""
        files = (path for path in self.target.rglob("*") if path.is_file())
        return {path.relative_to(self.target).as_posix(): path.read_bytes() for path in files}

    def test_owned_files_follow_the_plan_and_the_projects_stay(self) -> None:
        """Replaces one file, adds one, deletes one and keeps the project's settings."""
        written = replace_owned(self.target, K_RECORDED, K_NEW)

        kept = {"tools/steps.toml": K_OLD["tools/steps.toml"]}
        self.assertEqual(["tools/a.py", "tools/new.py"], sorted(written))
        self.assertEqual({**written, **kept}, self.held())

    def test_edited_file_stops_the_whole_update(self) -> None:
        """Names the edited file, whether it would be replaced or deleted, and writes nothing."""
        for key in K_RECORDED:
            with self.subTest(key=key):
                write_files(self.target, {**K_OLD, key: b"mine\n"})

                with self.assertRaisesRegex(InitError, key):
                    replace_owned(self.target, K_RECORDED, K_NEW)

                self.assertEqual({**K_OLD, key: b"mine\n"}, self.held())

    def test_checkout_with_other_line_endings_is_no_edit(self) -> None:
        """Replaces a file git checked out with CRLF."""
        write_files(self.target, {"tools/a.py": b"a = 1\r\n"})

        replace_owned(self.target, K_RECORDED, K_NEW)

        self.assertEqual(b"a = 2\n", self.held()["tools/a.py"])

    def test_recorded_path_init_does_not_own_is_refused(self) -> None:
        """Deletes nothing outside the target, above tools/ or among the project's own files."""
        victims = {
            "../victim.txt": self.outside / "victim.txt",
            "tools/../../victim.txt": self.outside / "victim.txt",
            "tools/../source/a.py": self.target / "source" / "a.py",
            "source/a.py": self.target / "source" / "a.py",
            "tools/steps.toml": self.target / "tools" / "steps.toml",
        }
        for key, path in victims.items():
            with self.subTest(key=key):
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"mine")

                with self.assertRaisesRegex(InitError, "does not own"):
                    replace_owned(self.target, {key: digest(b"mine")}, K_NEW)

                self.assertEqual(b"mine", path.read_bytes())


if __name__ == "__main__":
    unittest.main()
