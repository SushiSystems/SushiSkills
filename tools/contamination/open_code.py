# open_code.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs a session of OpenCode."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import final

from contamination.harness import Session, capture

K_SECONDS = 900
K_REPOSITORY = Path(__file__).resolve().parents[2]


def _build_permissions() -> dict[str, object]:
    """Returns what a session may do: edit its own folder and read the skills."""
    skills = [
        Path.home() / ".claude" / "skills",
        Path.home() / ".agents" / "skills",
        K_REPOSITORY / "skills",
    ]
    outside = {"*": "deny", **{f"{folder.as_posix()}/**": "allow" for folder in skills}}
    refused = dict.fromkeys(("bash", "webfetch", "websearch", "task"), "deny")
    return {**refused, "edit": "allow", "external_directory": outside}


@final
class OpenCode:
    """Runs OpenCode as the owner has set it up, without a shell, a network tool or subagents."""

    name = "opencode"

    def __init__(self, model: str) -> None:
        """Creates a harness whose sessions use one model, written provider/model."""
        self._model = model

    def run(self, folder: Path, prompt: str) -> Session:
        """Returns the session once it has ended."""
        command = [
            shutil.which("opencode") or "opencode", "run", "--standalone", "--auto",
            "--format", "json", "-m", self._model, prompt,
        ]
        settings = json.dumps({"permission": _build_permissions()})
        environment = {**os.environ, "OPENCODE_CONFIG_CONTENT": settings}
        return read_session(capture(command, folder, environment, K_SECONDS))


def read_session(lines: list[str]) -> Session:
    """Returns the session a stream of OpenCode events describes."""
    events = [json.loads(line) for line in lines if line.startswith("{")]
    parts = [event.get("part", {}) for event in events]
    inputs = [
        (part.get("tool"), part.get("state", {}).get("input", {}))
        for part in parts
        if part.get("tool")
    ]
    replies = [part["text"] for part in parts if part.get("text")]
    return Session(
        finished=bool(replies) and not any(event.get("type") == "error" for event in events),
        reply=replies[-1] if replies else "",
        skills=tuple(
            str(values.get("id") or values.get("name"))
            for tool, values in inputs
            if tool == "skill"
        ),
        reads=tuple(
            str(values.get("path") or values.get("filePath"))
            for tool, values in inputs
            if tool == "read"
        ),
        cost_usd=sum(float(part.get("cost") or 0.0) for part in parts),
    )
