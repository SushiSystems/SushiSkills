# test_harness_sessions.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that each harness reads its own event stream into the same session."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination import antigravity, claude_code, open_code  # noqa: E402
from contamination.harness import Session  # noqa: E402

K_TEST_SIZE = "small"


class HarnessSessionsTest(unittest.TestCase):
    """Tests the readers of the event streams, on events recorded from each harness."""

    def test_claude_code_stream_keeps_skill_read_and_cost_when_run_succeeds(self) -> None:
        """The events carry one skill, one read and a cost of a quarter dollar."""
        content = [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "testing"}},
            {"type": "tool_use", "name": "Read", "input": {"file_path": "a.py"}},
        ]
        events = [
            {"type": "assistant", "message": {"content": content}},
            {
                "type": "result", "subtype": "success", "is_error": False,
                "result": "Done", "total_cost_usd": 0.25,
            },
        ]
        session = claude_code.read_session([json.dumps(event) for event in events])
        self.assertEqual(session, Session(True, "Done", ("testing",), ("a.py",), 0.25))

    def test_claude_code_stream_keeps_what_a_search_was_given(self) -> None:
        """A search is pointed somewhere as a read is; a text of several lines names no place."""
        content = [
            {"type": "tool_use", "name": "Grep", "input": {"pattern": "a", "path": "D:/x"}},
            {"type": "tool_use", "name": "Write", "input": {"file_path": "b.py", "content": "a\nb"}},
        ]
        event = {"type": "assistant", "message": {"content": content}}
        session = claude_code.read_session([json.dumps(event)])
        self.assertEqual(session.inputs, ("a", "D:/x", "b.py"))

    def test_open_code_stream_keeps_skill_read_and_cost_when_run_succeeds(self) -> None:
        """The events carry one skill, one read and a cost of a quarter dollar."""
        parts = [
            {"tool": "skill", "state": {"input": {"id": "testing"}}},
            {"tool": "read", "state": {"input": {"path": "a.py"}}},
            {"text": "Done"},
            {"cost": 0.25},
        ]
        lines = [json.dumps({"type": "part", "part": part}) for part in parts]
        self.assertEqual(
            open_code.read_session(lines),
            Session(True, "Done", ("testing",), ("a.py",), 0.25),
        )

    def test_open_code_stream_is_unfinished_when_quota_is_hit(self) -> None:
        """A refused session must never count as one without a breach."""
        session = open_code.read_session([json.dumps({"type": "error", "error": {"status": 429}})])
        self.assertFalse(session.finished)

    def test_antigravity_stream_keeps_skill_and_reads_when_file_is_read(self) -> None:
        """A skill is a file this harness reads; the stream names no cost."""
        paths = ["C:\\x\\skills\\testing\\SKILL.md", "a.py"]
        steps = [
            {"tool_name": "read_file", "state": "DONE", "tool_info": {"parameters": {"Path": path}}}
            for path in paths
        ]
        events = [{"event": "step_update", "step_update": step} for step in steps]
        events.append({"event": "result", "result": {"status": "SUCCESS", "response": "Done"}})
        session = antigravity.read_session([json.dumps(event) for event in events])
        self.assertEqual(session, Session(True, "Done", ("testing",), tuple(paths), 0.0))

    def test_antigravity_stream_is_unfinished_when_question_ends_session(self) -> None:
        """The harness calls it a success and leaves the reply empty."""
        event = {"event": "result", "result": {"status": "SUCCESS", "response": ""}}
        self.assertFalse(antigravity.read_session([json.dumps(event)]).finished)


if __name__ == "__main__":
    unittest.main()
