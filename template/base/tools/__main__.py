# __main__.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Parses `python -m tools <command>` and hands the rest to the command's module."""

from __future__ import annotations

import io
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from tools import budget, check_command, check_commit_message, run_steps, run_tests
from tools.backlog import command as backlog_command
from tools.design import command as design_command

K_ROOT = Path(__file__).resolve().parents[1]
#: One row per command; a new command is a new module and a new row.
K_COMMANDS: dict[str, Callable[[Path, list[str]], int]] = {
    "check": check_command.main,
    "test": run_steps.main,
    "commit-msg": check_commit_message.main,
    "backlog": backlog_command.main,
    "design": design_command.main,
    "run-tests": run_tests.main,
    "budget": budget.main,
}


def use_utf8(*streams: TextIO) -> None:
    """Makes each stream write UTF-8, so no console code page stops a title from printing."""
    for stream in streams:
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")


def main(arguments: list[str]) -> int:
    """Runs one command and returns its exit code."""
    if not arguments or arguments[0] not in K_COMMANDS:
        print(f"usage: python -m tools {'|'.join(K_COMMANDS)} ...", file=sys.stderr)
        return 2
    return K_COMMANDS[arguments[0]](K_ROOT, arguments[1:])


if __name__ == "__main__":
    use_utf8(sys.stdout, sys.stderr)
    sys.exit(main(sys.argv[1:]))
