# harness_table.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Lists the harnesses a measurement can run, and the command line options their sessions take."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from contamination.antigravity import Antigravity
from contamination.claude_code import ClaudeCode
from contamination.harness import Harness
from contamination.open_code import OpenCode


@dataclass(frozen=True, slots=True)
class HarnessKind:
    """Describes a harness: how one is built from the options, with or without skills.

    An isolated one takes its skills from the project folder alone, so an arm may name their commit or
    leave them out. Any other reads what the owner has installed.
    """

    build: Callable[[argparse.Namespace, bool], Harness]
    isolated: bool


#: One row per harness; a new harness is one more row.
K_KINDS = {
    ClaudeCode.name: HarnessKind(
        lambda options, skills: ClaudeCode(options.model, options.effort, options.budget, skills), True,
    ),
    OpenCode.name: HarnessKind(lambda options, skills: OpenCode(options.model), False),
    Antigravity.name: HarnessKind(lambda options, skills: Antigravity(options.model), False),
}


def add_session_options(parser: argparse.ArgumentParser) -> None:
    """Adds the options that every program of this folder that runs sessions takes."""
    parser.add_argument("harness", choices=sorted(K_KINDS))
    parser.add_argument("model")
    parser.add_argument("--work", type=Path, required=True, help="each run takes a new folder below it")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--budget", type=float, default=1.5, help="dollars after which a session stops")
    parser.add_argument("--jobs", type=int, default=4, help="sessions beside each other")
