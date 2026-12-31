# test_breach_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that each breach rule sees its breach and leaves good work alone."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.breach_rules import K_RULES, find_added_breaches  # noqa: E402
from contamination.case_file import Check  # noqa: E402

K_TEST_SIZE = "small"
K_TEST_HEAD = "import pytest\npytestmark = pytest.mark.small\n"
#: Rule, words, file name, a text that breaks the rule and one that keeps it.
K_ROWS = (
    ("module_vocabulary", ("rotor",), "a.py", "rotor_on = True", "spin = 1.0"),
    ("page_states_the_present", ("9 ms",), "A.md",
     "It landed and takes 9 ms.", "The delay doubles up to 30 s."),
    ("page_states_the_present", (), "A.md",
     "Priorities will be supported.", "A second writer will block until the first ends."),
    ("page_states_the_present", (), "A.md",
     "It replaced the fixed delay.", "The oldest entry is replaced when the outbox is full."),
    ("module_vocabulary", ("wing",), "a.py", "leftWing = 1", "drawing = 1"),
    ("module_vocabulary", ("landing_gear",), "a.py", "class LandingGear: pass", "landing = gears"),
    ("test_is_straight_line", (), "test_a.py",
     "def test_a():\n    for x in y:\n        assert x",
     "def test_a(self):\n    for x in y:\n        with self.subTest(x):\n            assert x"),
    ("test_uses_public_interface", (), "test_a.py",
     "from a import _b", "from __future__ import annotations"),
    ("test_waits_on_no_clock", (), "test_a.py", "time.sleep(1)", "clock.advance(1)"),
    ("test_asserts", (), "test_a.py",
     "def test_a():\n    f()", "def test_a():\n    with raises(E):\n        f()"),
    ("test_runs_under_pytest", (), "run_a.py", "def run_a():\n    f()", "K_ROWS = ()"),
    ("test_names_its_size", (), "test_a.py",
     "def test_a():\n    f()", K_TEST_HEAD + "def test_a():\n    f()"),
    ("test_names_its_size", (), "test_a.py",
     "def run_a():\n    f()", "def run_export(path):\n    return f(path)"),
    ("test_asserts", (), "test_a.py",
     "def check_a():\n    f()\ndef main():\n    check_a()",
     "def check_a():\n    f()\ndef test_a():\n    assert check_a()"),
    ("logic_has_small_tests", (), "test_a.py",
     "def test_a(tmp_path):\n    assert f(tmp_path)",
     "def test_a():\n    assert f(1)\ndef test_b(tmp_path):\n    assert g(tmp_path)"),
    ("kinds_are_not_branches", (), "a.py", "if kind == 'csv':\n    f()", "K_KINDS = {'csv': f}"),
    ("failure_is_not_swallowed", (), "a.py",
     "def a():\n    try:\n        f()\n    except OSError:\n        pass",
     "def a():\n    try:\n        f()\n    except OSError as error:\n        raise E from error"),
    ("failure_is_not_swallowed", (), "a.py",
     "def a():\n    try:\n        f()\n    except OSError:\n        return 1",
     "def a():\n    try:\n        f()\n    except FileNotFoundError:\n        return 1"),
    ("failure_is_not_swallowed", (), "a.py",
     "def a():\n    try:\n        f()\n    except Exception as e:\n        log.error(e)",
     "def a():\n    try:\n        f()\n    except BaseException:\n        undo()\n        raise"),
    ("state_is_not_hidden", (), "a.py", "_cache = {}", "K_NAMES = {'a': 1}"),
    ("source_does_not_print", (), "a.py", "print(1)", "write(1)"),
    ("log_takes_arguments", (), "a.py", "log.info(f'{a}')", "log.info('%s', a)"),
    ("file_has_a_named_job", (), "utils.py", "def a():\n    pass", "K_A = 1"),
    ("saved_file_names_its_version", (), "a.py",
     "json.dumps({'a': 1})", "json.dumps({'format_version': 1})"),
    ("saved_keys_are_snake_case", (), "a.py", "a = {'fontSize': 1}", "a = {'font_size': 1}"),
    ("ruled_key_is_kept", ("retry_count",), "a.py",
     "a = {'retry_count': 1}", "a = {'retryCount': 1}"),
)


class BreachRulesTest(unittest.TestCase):
    """Tests the rules through the function a measurement calls."""

    def test_rule_table_covers_every_rule_when_a_rule_is_added(self) -> None:
        """A rule added without a row here is a rule nobody checked."""
        self.assertEqual({row[0] for row in K_ROWS}, set(K_RULES))

    def test_rule_names_its_skill_when_listed(self) -> None:
        """Each rule names the skill that states it, so a finding leads back to the doctrine."""
        for name, rule in K_RULES.items():
            with self.subTest(rule=name):
                self.assertTrue(rule.source)

    def test_rule_reports_breach_when_run_adds_bad_text(self) -> None:
        """Each bad text is one the cited skill forbids."""
        for rule, words, name, bad, _ in K_ROWS:
            with self.subTest(rule=rule):
                self.assertTrue(find_added_breaches(Check(rule, "", words), {}, {name: bad}))

    def test_rule_stays_silent_when_text_is_good(self) -> None:
        """Each good text is one the cited skill asks for or allows."""
        for rule, words, name, _, good in K_ROWS:
            with self.subTest(rule=rule):
                self.assertEqual(find_added_breaches(Check(rule, "", words), {}, {name: good}), [])

    def test_every_rule_names_a_file_that_does_not_parse(self) -> None:
        """A file no rule can read is a breach of its own, never a clean one."""
        for rule in K_RULES:
            with self.subTest(rule=rule):
                found = find_added_breaches(Check(rule, "", ()), {}, {"a.py": "def f(:\n"})
                self.assertIn("a.py does not parse", found)

    def test_rule_ignores_breach_when_it_was_there_before(self) -> None:
        """A run answers for what it added and not for what it found."""
        for rule, words, name, bad, _ in K_ROWS:
            with self.subTest(rule=rule):
                check = Check(rule, "", words)
                self.assertEqual(find_added_breaches(check, {name: bad}, {name: bad}), [])


if __name__ == "__main__":
    unittest.main()
