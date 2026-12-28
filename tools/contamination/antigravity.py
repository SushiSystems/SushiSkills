# antigravity.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs a session of the Antigravity command line and reads what happened in it."""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import final

from contamination.harness import Session, capture

K_SECONDS = 900
K_DENIED = ("command(*)", "read_url(*)", "browser(*)", "mcp(*)")
K_SKILL_PATH = re.compile(r"[\\/]skills[\\/]([\w-]+)[\\/]SKILL\.md$")


def _find_closed_places(folder: Path) -> list[Path]:
    """Returns each drive and home entry that is not a parent of the session's own folder."""
    drives = [Path(drive) for drive in os.listdrives()] if hasattr(os, "listdrives") else []
    places = [*drives, *Path.home().iterdir()]
    return [place for place in places if place.resolve() not in folder.resolve().parents]


def _build_settings(folder: Path) -> dict[str, object]:
    """Returns settings that let a session read, and deny writes to each closed place by name.

    The harness takes no wildcard in a write rule, so each closed place is named in full.
    """
    denied = [f"write_file({place.as_posix()})" for place in _find_closed_places(folder)]
    return {
        "toolPermission": "request-review",
        "permissions": {"allow": ["read_file(*)"], "deny": [*K_DENIED, *denied]},
    }


@final
class Antigravity:
    """Runs Antigravity as the owner has set it up, without a shell or the network."""

    name = "antigravity"

    def __init__(self, model: str) -> None:
        """Creates a harness that runs every session on one model, whose name holds its effort."""
        self._model = model

    def run(self, folder: Path, prompt: str) -> Session:
        """Returns the session once it has ended."""
        command = [
            shutil.which("agy") or "agy", "-p", prompt,
            "--model", self._model, "--mode", "accept-edits",
            "--settings", json.dumps(_build_settings(folder)),
            "--output-format", "stream-json", "--print-timeout", f"{K_SECONDS}s",
        ]
        return read_session(capture(command, folder, dict(os.environ), K_SECONDS))


def read_session(lines: list[str]) -> Session:
    """Returns the session a stream of Antigravity events describes; it names no price."""
    events = [json.loads(line) for line in lines if line.startswith("{")]
    steps = [event["step_update"] for event in events if event.get("event") == "step_update"]
    reads = [
        str(step["tool_info"]["parameters"].get("Path", ""))
        for step in steps
        if step.get("tool_name") == "read_file" and step.get("state") == "DONE"
    ]
    results = [event["result"] for event in events if event.get("event") == "result"]
    result = results[-1] if results else {}
    return Session(
        # A question nobody can answer ends the session as a success with no reply.
        finished=result.get("status") == "SUCCESS" and bool(result.get("response")),
        reply=str(result.get("response", "")),
        skills=tuple(match.group(1) for path in reads if (match := K_SKILL_PATH.search(path))),
        reads=tuple(reads),
        cost_usd=0.0,
    )
