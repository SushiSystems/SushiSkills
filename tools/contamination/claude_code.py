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

from contamination.harness import Session, capture, select_inputs

K_SECONDS = 900
K_ALLOWED = "Read Glob Grep Edit Write Skill"
K_REFUSED = (
    "Bash PowerShell Agent Workflow WebSearch WebFetch EnterWorktree "
    "SendMessage RemoteTrigger CronCreate PushNotification ListAgents SavePlugin ScheduleWakeup"
)


@final
class ClaudeCode:
    """Runs Claude Code on what the session's folder holds, without servers, a shell or subagents."""

    name = "claude-code"

    def __init__(self, model: str, effort: str, budget_usd: float, with_skills: bool) -> None:
        """Creates a harness whose sessions each stop at the budget.

        With skills it reads the project's and none the owner has installed; without, it reads neither.
        """
        self._options = ["--model", model, "--effort", effort, "--max-budget-usd", str(budget_usd)]
        self._options += ["--setting-sources", "project"] if with_skills else ["--safe-mode"]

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
        # A session of its own memory folder would leave one behind for every trial.
        environment = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
        return read_session(capture(command, folder, environment, K_SECONDS))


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
        inputs=select_inputs(block["input"] for block in blocks if block["name"] != "Skill"),
        cost_usd=float(result.get("total_cost_usd", 0.0)),
    )
