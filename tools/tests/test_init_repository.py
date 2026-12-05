# test_init_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that init builds a repository whose own check passes."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))

import init_repository  # noqa: E402


K_TEST_SIZE = "medium"


class InitRepositoryTest(unittest.TestCase):
    """Initialises into temporary folders."""

    def setUp(self) -> None:
        """Creates an empty target."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.target = Path(folder.name) / "demo"

    def run_init(self, *extra: str) -> int:
        """Runs the command line on the target."""
        return init_repository.main([str(self.target), *extra])

    def check_new_repository(self) -> subprocess.CompletedProcess[str]:
        """Runs the new repository's own check command."""
        return subprocess.run(
            [sys.executable, "-m", "tools", "check"],
            cwd=self.target,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_each_language_passes_its_check_unedited(self) -> None:
        """Checks python, rust and no language."""
        for extra in (("--lang", "python"), ("--lang", "rust"), ("--lang", "cpp"), ()):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as folder:
                self.target = Path(folder) / "demo"
                self.assertEqual(0, self.run_init(*extra, "--ci"))

                done = self.check_new_repository()

                self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def test_existing_file_is_never_overwritten(self) -> None:
        """Refuses and leaves the file."""
        self.target.mkdir()
        (self.target / "README.md").write_text("mine", encoding="utf-8")

        self.assertEqual(1, self.run_init())
        self.assertEqual("mine", (self.target / "README.md").read_text(encoding="utf-8"))
        self.assertFalse((self.target / "skills").exists())

    def test_update_keeps_the_project_files_and_languages(self) -> None:
        """Leaves project files and keeps the chosen language without --lang."""
        self.run_init("--lang", "python")
        (self.target / "AGENTS.md").write_text("mine", encoding="utf-8")
        (self.target / "tools" / "steps.toml").write_text("", encoding="utf-8")
        (self.target / "tools" / "README.md").write_text("own", encoding="utf-8")

        self.assertEqual(0, self.run_init("--update"))

        self.assertEqual("mine", (self.target / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual("", (self.target / "tools" / "steps.toml").read_text("utf-8"))
        self.assertEqual("own", (self.target / "tools" / "README.md").read_text("utf-8"))
        text = (self.target / init_repository.K_SKILL_MAP).read_text(encoding="utf-8")
        self.assertIn("`python-code-style`", text)

    def test_update_refuses_an_edited_upstream_file(self) -> None:
        """Names the file and leaves it."""
        self.run_init()
        skill = self.target / "skills" / "testing" / "SKILL.md"
        skill.write_text("edited", encoding="utf-8")

        self.assertEqual(1, self.run_init("--update"))
        self.assertEqual("edited", skill.read_text(encoding="utf-8"))

    def test_update_accepts_a_crlf_checkout(self) -> None:
        """Does not call a line-ending change an edit."""
        self.run_init()
        skill = self.target / "skills" / "testing" / "SKILL.md"
        skill.write_bytes(skill.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))

        self.assertEqual(0, self.run_init("--update"))

    def test_update_deletes_what_is_no_longer_copied(self) -> None:
        """Removes a recorded file the source dropped."""
        self.run_init()
        old = self.target / "skills" / "old" / "SKILL.md"
        old.parent.mkdir()
        old.write_bytes(b"old")
        manifest = init_repository.read_manifest(self.target)
        files = {**manifest.files, "skills/old/SKILL.md": init_repository.digest(b"old")}
        init_repository.write_manifest(
            self.target,
            init_repository.Manifest(manifest.commit, manifest.languages, files),
        )

        self.assertEqual(0, self.run_init("--update"))
        self.assertFalse(old.exists())

    def test_notice_keeps_the_sources_of_the_humanizer_rules(self) -> None:
        """Carries the outside licences with the copied skill."""
        self.run_init()

        text = (self.target / "NOTICE.md").read_text(encoding="utf-8")

        self.assertIn("CC BY-SA 4.0", text)
        self.assertIn("Open Government Licence v3.0", text)

    def test_skill_map_lists_only_copied_skills(self) -> None:
        """Keeps the chosen language and drops the others."""
        self.run_init("--lang", "rust")

        text = (self.target / init_repository.K_SKILL_MAP).read_text(encoding="utf-8")

        self.assertIn("`rust-code-style`", text)
        self.assertNotIn("`python-code-style`", text)

    def test_cpp_copies_the_tolerance_helper_and_the_skills_it_names(self) -> None:
        """Copies tests/support/tolerance.hpp and the skills cpp-code-style cites."""
        self.run_init("--lang", "cpp")

        self.assertTrue((self.target / "tests" / "support" / "tolerance.hpp").is_file())
        for name in ("cpp-code-style", "build-throughput", "performance"):
            self.assertTrue((self.target / "skills" / name / "SKILL.md").is_file(), name)

    def test_each_language_copies_its_test_timeouts(self) -> None:
        """Copies the conftest.py of Python and the nextest profile of Rust."""
        for language, path in (("python", "conftest.py"), ("rust", ".config/nextest.toml")):
            with self.subTest(language=language), tempfile.TemporaryDirectory() as folder:
                self.target = Path(folder) / "demo"
                self.run_init("--lang", language)

                self.assertTrue((self.target / path).is_file())

