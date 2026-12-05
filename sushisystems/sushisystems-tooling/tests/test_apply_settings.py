# test_apply_settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests how the Sushi settings, the AGENTS.md block and the CLAUDE.md line are written to a repository."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import apply_settings  # noqa: E402
import skill_map  # noqa: E402

K_SETTINGS = 'K_CLOSED = True\nK_LICENSE_HOLDER = "Kept Holder"\n'
K_MANIFEST = '[module]\nname = "x"\nalias = "sx"\n'
K_COMMANDS = (("sx", "`sx backlog next`"), (None, "`python -m sushicore.backlog next`"))


class MissingSettingsTest(unittest.TestCase):
    """Covers the decision on which constants a settings text lacks."""

    K_TEST_SIZE = "small"

    def test_a_text_that_holds_every_missing_constant_lacks_none(self) -> None:
        body = "".join(f"{name} = {value!r}\n" for name, value in apply_settings.missing_settings(K_SETTINGS, "x"))
        self.assertEqual(apply_settings.missing_settings(K_SETTINGS + body, "x"), [])

    def test_sushilog_lacks_no_logger_constant(self) -> None:
        names = {name for name, _ in apply_settings.missing_settings(K_SETTINGS, "sushilog")}
        self.assertFalse(names & set(apply_settings.K_LOGGER_NAMES))

    def test_every_other_repository_lacks_the_three_logger_constants(self) -> None:
        for module in ("x", None):
            with self.subTest(module=module):
                names = {name for name, _ in apply_settings.missing_settings(K_SETTINGS, module)}
                self.assertLessEqual(set(apply_settings.K_LOGGER_NAMES), names)


class ApplySettingsTest(unittest.TestCase):
    """Builds a repository with a settings file and a manifest for each test."""

    K_TEST_SIZE = "medium"

    def setUp(self) -> None:
        self._folder = tempfile.TemporaryDirectory()
        self.root = Path(self._folder.name)
        (self.root / "tools").mkdir()
        (self.root / "tools" / "settings.py").write_text(K_SETTINGS, encoding="utf-8")
        (self.root / "sushi-module.toml").write_text(K_MANIFEST, encoding="utf-8")

    def tearDown(self) -> None:
        self._folder.cleanup()

    def _settings(self) -> str:
        return (self.root / "tools" / "settings.py").read_text(encoding="utf-8")

    def _claude(self) -> str:
        return (self.root / "CLAUDE.md").read_text(encoding="utf-8")

    def _agents(self) -> str:
        return (self.root / "AGENTS.md").read_text(encoding="utf-8")

    def test_the_missing_constants_are_appended(self) -> None:
        apply_settings.apply_to_settings(self.root)
        self.assertIn("K_MODULE_MANIFEST = 'sushi-module.toml'", self._settings())

    def test_the_licence_project_is_never_written(self) -> None:
        for manifest in (True, False):
            with self.subTest(manifest=manifest):
                if not manifest:
                    (self.root / "sushi-module.toml").unlink()
                self.assertNotIn("K_LICENSE_PROJECT", apply_settings.apply_to_settings(self.root))

    def test_a_missing_licence_project_is_reported_unwritten(self) -> None:
        for manifest in (True, False):
            with self.subTest(manifest=manifest):
                if not manifest:
                    (self.root / "sushi-module.toml").unlink()
                self.assertEqual(apply_settings.unwritten_settings(self.root), ["K_LICENSE_PROJECT"])

    def test_a_defined_licence_project_is_not_reported(self) -> None:
        (self.root / "tools" / "settings.py").write_text(K_SETTINGS + 'K_LICENSE_PROJECT = "X"\n', encoding="utf-8")
        self.assertEqual(apply_settings.unwritten_settings(self.root), [])

    def test_the_existing_lines_stay_first(self) -> None:
        apply_settings.apply_to_settings(self.root)
        self.assertTrue(self._settings().startswith(K_SETTINGS))

    def test_a_defined_constant_is_not_added(self) -> None:
        self.assertNotIn("K_LICENSE_HOLDER", apply_settings.apply_to_settings(self.root))

    def test_the_result_is_a_python_file_with_the_values_intact(self) -> None:
        apply_settings.apply_to_settings(self.root)
        namespace: dict[str, object] = {}
        exec(compile(self._settings(), "settings.py", "exec"), namespace)  # noqa: S102
        self.assertEqual(namespace["K_TOOLING_PACKAGE"], "sushicore")
        self.assertEqual(namespace["K_MODULE_HEADINGS"], ("## Standalone", "## With SushiHub"))
        self.assertIn("SUSHISTACK_HOME", namespace["K_MODULE_WORKSPACE_READ"])
        self.assertTrue(namespace["K_CLOSED"])

    def test_a_repository_without_a_manifest_gets_no_manifest_constant(self) -> None:
        (self.root / "sushi-module.toml").unlink()
        self.assertNotIn("K_MODULE_MANIFEST", apply_settings.apply_to_settings(self.root))

    def test_a_stale_block_in_agents_is_replaced_by_the_template(self) -> None:
        stale = f"{apply_settings.K_BLOCK_BEGIN}\n## Backlog and design\n\nold\n{apply_settings.K_BLOCK_END}"
        (self.root / "AGENTS.md").write_text(f"# Agents\n\n{stale}\n\n## Kept\n", encoding="utf-8")
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertEqual(self._agents(), f"# Agents\n\n{apply_settings.marked_block('sx')}\n\n## Kept\n")

    def test_a_current_block_is_not_written_again(self) -> None:
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertFalse(apply_settings.apply_to_agents(self.root, "sx"))

    def test_the_block_goes_after_the_existing_text(self) -> None:
        (self.root / "AGENTS.md").write_text("# Project\n", encoding="utf-8")
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertTrue(self._agents().startswith("# Project\n"))

    def test_a_repository_without_an_agents_file_gets_one_with_its_commands(self) -> None:
        for alias, command in K_COMMANDS:
            with self.subTest(alias=alias):
                (self.root / "AGENTS.md").unlink(missing_ok=True)
                self.assertTrue(apply_settings.apply_to_agents(self.root, alias))
                self.assertIn(command, self._agents())

    def test_claude_gets_the_agents_line_after_its_text(self) -> None:
        (self.root / "CLAUDE.md").write_text("# Project\n\nkept\n", encoding="utf-8")
        apply_settings.apply_to_claude(self.root)
        self.assertEqual(self._claude(), "# Project\n\nkept\n\n@AGENTS.md\n")

    def test_an_unmarked_block_of_an_older_run_is_replaced_not_doubled(self) -> None:
        (self.root / "AGENTS.md").write_text("# Agents\n\n## Backlog and design\n\nold\n\n## Kept\n", encoding="utf-8")
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertEqual(self._agents(), f"# Agents\n\n## Kept\n\n{apply_settings.marked_block('sx')}\n")

    def test_an_unmarked_agents_loses_every_section_the_block_owns(self) -> None:
        owned = "".join(f"{heading}\n\nold\n\n" for heading in apply_settings.block_headings())
        (self.root / "AGENTS.md").write_text(f"# Agents\n\n{owned}## Kept\n", encoding="utf-8")
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertEqual(self._agents(), f"# Agents\n\n## Kept\n\n{apply_settings.marked_block('sx')}\n")

    def test_claude_loses_the_unmarked_block_and_gets_the_agents_line(self) -> None:
        (self.root / "CLAUDE.md").write_text("# Project\n\n## Backlog and design\n\nold\n", encoding="utf-8")
        apply_settings.apply_to_claude(self.root)
        self.assertEqual(self._claude(), "# Project\n\n@AGENTS.md\n")

    def test_claude_loses_every_section_the_block_owns_and_keeps_its_own(self) -> None:
        owned = "".join(f"{heading}\n\nold\n\n" for heading in apply_settings.block_headings())
        (self.root / "CLAUDE.md").write_text(f"@AGENTS.md\n\n{owned}## Local\n\nkept\n", encoding="utf-8")
        apply_settings.apply_to_claude(self.root)
        self.assertEqual(self._claude(), "@AGENTS.md\n\n## Local\n\nkept\n")

    def test_claude_that_holds_the_agents_line_is_not_written(self) -> None:
        (self.root / "CLAUDE.md").write_text("@AGENTS.md\n\n# Local\n", encoding="utf-8")
        self.assertFalse(apply_settings.apply_to_claude(self.root))

    def test_the_alias_comes_from_the_manifest(self) -> None:
        self.assertEqual(apply_settings.alias_of(self.root), "sx")

    def test_the_module_name_comes_from_the_manifest(self) -> None:
        self.assertEqual(apply_settings.module_name_of(self.root), "x")

    def test_no_manifest_gives_no_alias(self) -> None:
        (self.root / "sushi-module.toml").unlink()
        self.assertIsNone(apply_settings.alias_of(self.root))

    def test_the_command_refuses_a_root_without_settings(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(apply_settings.main([str(self.root / "tools")]), 2)

    def test_the_command_applies_to_a_root_with_settings(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(apply_settings.main([str(self.root)]), 0)

    def test_the_command_reports_a_missing_licence_project(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            apply_settings.main([str(self.root)])
        self.assertIn("K_LICENSE_PROJECT not written: set it to the product name the licence blocks use", output.getvalue())


class ClaudeBlockTest(unittest.TestCase):
    """Covers the block read from the template for a CLI alias or for none."""

    K_TEST_SIZE = "medium"

    def test_the_block_owns_the_backlog_and_the_skills_sections(self) -> None:
        self.assertEqual(apply_settings.block_headings(), ["## Backlog and design", "## Skills"])

    def test_the_alias_replaces_every_placeholder(self) -> None:
        for alias, command in K_COMMANDS:
            with self.subTest(alias=alias):
                block = apply_settings.claude_block(alias)
                self.assertIn(command, block)
                self.assertNotIn("<alias>", block)


if __name__ == "__main__":
    unittest.main()


class TestSkillMap(unittest.TestCase):
    """The skill map the block carries, read from the doctrine map and the layer's pairs."""

    K_TEST_SIZE = "small"

    def test_a_paired_doctrine_skill_brings_its_sushi_skill_in_the_same_row(self) -> None:
        self.assertIn("`testing`, `sushisystems-testing` |", skill_map.skill_map())

    def test_an_unpaired_doctrine_skill_stands_alone(self) -> None:
        self.assertIn("| `humanizer` |", skill_map.skill_map())

    def test_the_block_holds_the_map_and_no_placeholder(self) -> None:
        block = apply_settings.claude_block("sx")
        self.assertIn(skill_map.skill_map(), block)
        self.assertNotIn(skill_map.K_MAP_PLACEHOLDER, block)



class TestTestTimes(unittest.TestCase):
    """The per-size test budgets the settings run writes."""

    K_TEST_SIZE = "small"

    def test_a_settings_file_without_test_times_gets_them(self) -> None:
        names = [name for name, _ in apply_settings.missing_settings("", None)]
        self.assertIn("K_TEST_TIMES", names)

    def test_a_settings_file_with_test_times_keeps_its_own(self) -> None:
        names = [name for name, _ in apply_settings.missing_settings("K_TEST_TIMES = {}\n", None)]
        self.assertNotIn("K_TEST_TIMES", names)


class TestAliasAndCheck(unittest.TestCase):
    """The alias read without a manifest, and the check of a written block."""

    K_TEST_SIZE = "small"

    def setUp(self) -> None:
        self._scratch = tempfile.TemporaryDirectory()
        self.root = Path(self._scratch.name)

    def tearDown(self) -> None:
        self._scratch.cleanup()

    def test_a_repository_without_a_manifest_takes_its_shortest_script_name(self) -> None:
        (self.root / "cli").mkdir()
        (self.root / "cli" / "pyproject.toml").write_text(
            '[project.scripts]\nhub = "a:main"\nsushihub = "a:main"\n\n[tool.x]\n', encoding="utf-8")
        self.assertEqual(apply_settings.alias_of(self.root), "hub")

    def test_a_repository_without_a_cli_has_no_alias(self) -> None:
        self.assertIsNone(apply_settings.alias_of(self.root))

    def test_a_written_block_is_current_and_an_older_one_is_not(self) -> None:
        self.assertFalse(apply_settings.block_is_current(self.root, "sx"))
        apply_settings.apply_to_agents(self.root, "sx")
        self.assertTrue(apply_settings.block_is_current(self.root, "sx"))
