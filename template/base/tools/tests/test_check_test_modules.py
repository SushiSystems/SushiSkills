# test_check_test_modules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the check that every Rust test file is a module of a test binary."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check_test_modules import check_test_modules

K_TEST_SIZE = "medium"
K_WORKSPACE = '[workspace]\nmembers = ["modules/core"]\n'
K_MEMBER = '[package]\nname = "core"\n\n[[test]]\nname = "core"\npath = "../../tests/core/main.rs"\n'
K_SINGLE = '[package]\nname = "one"\n'
K_MAIN = """mod support;
mod test_a;
// mod test_commented;
#[path = "../shared/fake.rs"]
mod fake;
"""


def findings(files: dict[str, str]) -> list[str]:
    """Returns the findings over a tree with these files."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for key, text in files.items():
            path = root / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return check_test_modules(root)


def workspace(extra: dict[str, str]) -> list[str]:
    """Returns the findings over a small workspace with these files added."""
    files = {
        "Cargo.toml": K_WORKSPACE,
        "modules/core/Cargo.toml": K_MEMBER,
        "tests/core/main.rs": K_MAIN,
        "tests/core/test_a.rs": "mod helper;\n",
        "tests/core/test_a/helper.rs": "",
        "tests/core/support/mod.rs": "pub(crate) mod clock;\n",
        "tests/core/support/clock.rs": "",
        "tests/shared/fake.rs": "",
        **extra,
    }
    return findings(files)


def reported(found: list[str]) -> list[str]:
    """Returns the files the findings name."""
    return [finding.split(":")[0] for finding in found]


class TestModulesTest(unittest.TestCase):
    """Tests which files a test binary reaches."""

    def test_every_form_of_declaration_reaches_its_file(self) -> None:
        """Reports nothing for nested, directory and `#[path]` modules."""
        self.assertEqual([], workspace({}))

    def test_undeclared_and_commented_out_files_are_reported(self) -> None:
        """Reports a file no statement names and one only a comment names."""
        found = workspace({"tests/core/test_b.rs": "", "tests/core/test_commented.rs": ""})

        self.assertEqual(["tests/core/test_b.rs", "tests/core/test_commented.rs"], reported(found))

    def test_main_file_no_manifest_targets_reaches_nothing(self) -> None:
        """Reports a folder whose `main.rs` is no test target."""
        found = workspace({"tests/lost/main.rs": "mod test_c;\n", "tests/lost/test_c.rs": ""})

        self.assertEqual(2, len(found))

    def test_targets_cargo_finds_by_itself_reach_their_modules(self) -> None:
        """Reports nothing for `tests/*.rs` and `tests/*/main.rs` of a single package."""
        files = {
            "Cargo.toml": K_SINGLE,
            "tests/first.rs": "mod shared;\n",
            "tests/shared/mod.rs": "",
            "tests/second/main.rs": "mod part;\n",
            "tests/second/part.rs": "",
            "tests/third/lost.rs": "",
        }

        self.assertEqual(["tests/third/lost.rs"], reported(findings(files)))

    def test_tests_folder_of_a_member_is_read_too(self) -> None:
        """Reports a lost file beside a package of the workspace, and keeps what its binary declares."""
        files = {
            "modules/core/tests/integration/main.rs": "mod reads;\n",
            "modules/core/tests/integration/reads.rs": "",
            "modules/core/tests/integration/lost.rs": "",
        }

        self.assertEqual(["modules/core/tests/integration/lost.rs"], reported(workspace(files)))

    def test_autotests_off_leaves_only_the_named_targets(self) -> None:
        """Reports a file Cargo no longer picks up, and keeps a target named without a path."""
        files = {
            "Cargo.toml": K_SINGLE + 'autotests = false\n\n[[test]]\nname = "named"\n',
            "tests/named.rs": "",
            "tests/other.rs": "",
        }

        self.assertEqual(["tests/other.rs"], reported(findings(files)))

    def test_tree_without_a_manifest_is_not_judged(self) -> None:
        """Reports nothing for Rust files outside a Cargo repository."""
        self.assertEqual([], findings({"tests/data/case.rs": ""}))


if __name__ == "__main__":
    unittest.main()
