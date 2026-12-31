# harness.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Declares what the measurement needs from an agent harness."""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

K_LOGGER = logging.getLogger("sushiskills.contamination.harness")


@dataclass(frozen=True, slots=True)
class Session:
    """Holds what one unattended session left behind; inputs are the one-line texts its tools were given."""

    finished: bool
    reply: str
    skills: tuple[str, ...]
    inputs: tuple[str, ...]
    cost_usd: float


class Harness(Protocol):
    """Runs one agent session in a folder, with no shell and no network tool."""

    name: str

    def run(self, folder: Path, prompt: str) -> Session:
        """Returns the session once it has ended."""


def select_inputs(calls: Iterable[Mapping[str, object]]) -> tuple[str, ...]:
    """Returns each one-line text among the inputs of tool calls: a path, a pattern, a name."""
    return tuple(
        value
        for call in calls
        for value in call.values()
        if isinstance(value, str) and value and "\n" not in value
    )


def capture(
    command: list[str], folder: Path, environment: dict[str, str], seconds: int,
) -> list[str]:
    """Returns the lines a command prints; a command past its time is stopped and returns none."""
    # OpenCode takes its folder from PWD and not from the process, so both name the same one.
    try:
        done = subprocess.run(
            command,
            cwd=folder,
            env={**environment, "PWD": str(folder)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        K_LOGGER.warning("%s ran past %s s in %s and was stopped", command[0], seconds, folder)
        return []
    return done.stdout.splitlines()
