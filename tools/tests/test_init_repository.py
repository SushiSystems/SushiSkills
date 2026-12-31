# test_init_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests what init writes into another repository, and what it refuses to replace or delete there."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))

from init_repository import Request, initialise, languages_available, plan  # noqa: E402
from manifest import read_manifest  # noqa: E402
from owned_files import InitError  # noqa: E402

K_TEST_SIZE = "medium"
#: Prints what the new repository's own checkers find and which language step would run in it.
K_FIRST_CHECK = """
from pathlib import Path
from tools.check_command import run_checkers
from tools.run_steps import _exists, load_steps
root = Path.cwd()
print(*run_checkers(root), sep="\\n")
steps = load_steps(root / "tools" / "steps.toml")
print(*(s.name for s in steps if any(_exists(root, p) for p in s.requires)), sep=",")
"""


class InitRepositoryTest(unittest.TestCase):
    """Runs init on a target in a temporary folder."""

    def setUp(self) -> None:
        """Creates the folder that holds the target and what lies beside it."""
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.outside = Path(folder.name)
        self.request = Request(self.outside / "target", "Acme", (), False, False)
        self.update = replace(self.request, is_update=True)

    def read(self, key: str) -> str:
        """Returns the text of a file of the target."""
        return (self.request.target / key).read_text(encoding="utf-8")

    def test_new_repository_passes_its_own_first_check(self) -> None:
        """Finds nothing in it, whatever languages it starts with, and runs no step without work."""
        initialise(replace(self.request, languages=languages_available(), with_ci=True))

        done = subprocess.run(
            [sys.executable, "-B", "-c", K_FIRST_CHECK],
            cwd=self.request.target,
            capture_output=True,
            text=True,
            timeout=9,
            check=False,
        )

        self.assertEqual(("\ntools-tests\n", ""), (done.stdout, done.stderr))

    def test_agent_file_names_the_project_and_its_language_skills(self) -> None:
        """Fills in the name and the packs, and writes none where no language is chosen."""
        rust = plan(replace(self.request, languages=("rust",)))["AGENTS.md"].decode("utf-8")
        bare = plan(self.request)["AGENTS.md"].decode("utf-8")

        self.assertIn("\nPacks: rust-code-style\n\nAcme. ", rust)
        self.assertIn("\nPacks: none\n", bare)

    def test_each_copied_header_names_a_licence_that_is_there(self) -> None:
        """Rewrites the licence line of the tools and of the files a language brings."""
        files = plan(replace(self.request, languages=("python",)))

        for key in ("conftest.py", "tools/finding.py"):
            with self.subTest(key=key):
                self.assertIn(b"See skills/LICENSE.", files[key])
        self.assertIn("skills/LICENSE", files)
        self.assertIn(b"- `conftest.py`", files["NOTICE.md"])

    def test_existing_file_is_never_overwritten(self) -> None:
        """Names the file and writes nothing."""
        self.request.target.mkdir()
        (self.request.target / "README.md").write_text("mine", encoding="utf-8")

        with self.assertRaisesRegex(InitError, "README.md"):
            initialise(self.request)

        self.assertEqual(["README.md"], [path.name for path in self.request.target.iterdir()])

    def test_update_restores_a_missing_tool_and_leaves_the_projects_files(self) -> None:
        """Writes the tool back, keeps an edited settings file and records what it wrote."""
        initialise(self.request)
        before = read_manifest(self.request.target)
        (self.request.target / "tools" / "finding.py").unlink()
        (self.request.target / "tools" / "steps.toml").write_text("mine", encoding="utf-8")

        initialise(self.update)

        self.assertIn("format_finding", self.read("tools/finding.py"))
        self.assertEqual("mine", self.read("tools/steps.toml"))
        self.assertEqual(before, read_manifest(self.request.target))

    def test_update_refuses_what_it_would_not_add(self) -> None:
        """Says so for a language and for the workflow."""
        for asked in (replace(self.update, languages=("rust",)), replace(self.update, with_ci=True)):
            with self.subTest(asked=asked), self.assertRaisesRegex(InitError, "by hand"):
                initialise(asked)

    def test_update_needs_the_manifest_init_writes(self) -> None:
        """Refuses a folder init never wrote to."""
        with self.assertRaisesRegex(InitError, "init_manifest.json"):
            initialise(self.update)


if __name__ == "__main__":
    unittest.main()
