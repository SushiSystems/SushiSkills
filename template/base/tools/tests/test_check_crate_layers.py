# test_check_crate_layers.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the check of the workspace's dependency graph."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check_crate_layers import check_crate_layers

K_TEST_SIZE = "medium"
K_WORKSPACE = """[workspace]
members = ["modules/domain/rules", "modules/domain/clock", "modules/service/book"]
"""
K_LAYERS = """[crate_layers]
order = ["domain", "service"]
"""


def manifest(name: str, *depends: str) -> str:
    """Returns a crate manifest that depends on the named crates."""
    lines = "".join(f'{each} = {{ path = "../{each}" }}\n' for each in depends)
    return f'[package]\nname = "{name}"\n\n[dependencies]\n{lines}'


def findings(rules: tuple[str, ...], book: tuple[str, ...], layers: str) -> list[str]:
    """Returns the findings over a workspace of three crates with these dependencies."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        files = {
            "Cargo.toml": K_WORKSPACE,
            "tools/steps.toml": layers,
            "modules/domain/rules/Cargo.toml": manifest("rules", *rules),
            "modules/domain/clock/Cargo.toml": manifest("clock"),
            "modules/service/book/Cargo.toml": manifest("book", *book),
        }
        for key, text in files.items():
            path = root / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return check_crate_layers(root)


class CrateLayersTest(unittest.TestCase):
    """Tests the rules of the dependency graph."""

    def test_repository_that_sets_no_tiers_is_not_judged(self) -> None:
        """Reports nothing without `[crate_layers]`."""
        self.assertEqual([], findings(("book",), (), ""))

    def test_dependency_on_a_lower_tier_is_accepted(self) -> None:
        """Reports nothing for a service that uses domain crates."""
        self.assertEqual([], findings((), ("rules", "clock"), K_LAYERS))

    def test_dependency_inside_a_tier_is_reported_at_its_line(self) -> None:
        """Reports a domain crate that uses another one."""
        found = findings(("clock",), (), K_LAYERS)

        expected = "rule_crate_edge: rules (domain) may not use clock (domain)"
        self.assertEqual([f"modules/domain/rules/Cargo.toml:5: {expected}"], found)

    def test_dependency_on_a_higher_tier_is_reported(self) -> None:
        """Reports a domain crate that uses a service."""
        found = findings(("book",), (), K_LAYERS)

        self.assertEqual(1, len(found))
        self.assertIn("rules (domain) may not use book (service)", found[0])

    def test_named_edge_is_accepted_and_an_unused_one_reported(self) -> None:
        """Holds the list of named edges to what the manifests have."""
        named = K_LAYERS + 'allow = [["rules", "clock"]]\n'

        self.assertEqual([], findings(("clock",), (), named))
        self.assertIn("rule_named_edge_exists", findings((), (), named)[0])

    def test_folder_that_is_no_tier_is_reported(self) -> None:
        """Reports every crate whose folder the order leaves out."""
        found = findings((), (), '[crate_layers]\norder = ["domain"]\n')

        self.assertEqual(1, len(found))
        self.assertIn("rule_known_tier: book", found[0])


if __name__ == "__main__":
    unittest.main()
