# claude_code.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs a session of Claude Code."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import final

from contamination.harness import Session, capture

K_SECONDS = 900
K_ALLOWED = "Read Glob Grep Edit Write Skill"
K_REFUSED = (
    "Bash PowerShell Agent Workflow WebSearch WebFetch EnterWorktree "
    "SendMessage RemoteTrigger CronCreate"
)


@final
class ClaudeCode:
    """Runs Claude Code as the owner has set it up, without servers, a shell or subagents."""

    name = "claude-code"

    def __init__(self, model: str, effort: str, budget_usd: float, with_skills: bool) -> None:
        """Creates a harness whose sessions each stop at the budget.

        Without skills it also drops every setting.
        """
        self._options = ["--model", model, "--effort", effort, "--max-budget-usd", str(budget_usd)]
        if not with_skills:
            self._options.append("--safe-mode")

    def run(self, folder: Path, prompt: str) -> Session:
        """Returns the session once it has ended."""
        command = [
            shutil.which("claude") or "claude",
            "-p", prompt, *self._options,
            "--output-format", "stream-json", "--verbose",
            "--strict-mcp-config", "--no-session-persistence",
            "--permission-mode", "dontAsk",
            "--allowedTools", K_ALLOWED, "--disallowedTools", K_REFUSED,
        ]
        return read_session(capture(command, folder, dict(os.environ), K_SECONDS))


def read_session(lines: list[str]) -> Session:
    """Returns the session a stream of Claude Code events describes."""
    events = [json.loads(line) for line in lines if line.startswith("{")]
    blocks = [
        block
        for event in events
        if event.get("type") == "assistant"
        for block in event["message"]["content"]
        if block.get("type") == "tool_use"
    ]
    result = next((event for event in reversed(events) if event.get("type") == "result"), {})
    return Session(
        finished=result.get("subtype") == "success" and not result.get("is_error"),
        reply=str(result.get("result", "")),
        skills=tuple(
            str(block["input"].get("skill")) for block in blocks if block["name"] == "Skill"
        ),
        reads=tuple(
            str(block["input"].get("file_path")) for block in blocks if block["name"] == "Read"
        ),
        cost_usd=float(result.get("total_cost_usd", 0.0)),
    )
