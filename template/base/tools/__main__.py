# __main__.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Parses `python -m tools <command>` and hands the rest to the command's module."""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

from tools import budget, check_command, check_commit_message, pre_commit, run_steps, run_tests
from tools.backlog import command as backlog_command
from tools.design import command as design_command

K_ROOT = Path(__file__).resolve().parents[1]
#: One row per command; a new command is a new module and a new row.
K_COMMANDS: dict[str, Callable[[Path, list[str]], int]] = {
    "check": check_command.main,
    "test": run_steps.main,
    "pre-commit": pre_commit.main,
    "commit-msg": check_commit_message.main,
    "backlog": backlog_command.main,
    "design": design_command.main,
    "run-tests": run_tests.main,
    "budget": budget.main,
}


def main(arguments: list[str]) -> int:
    """Runs one command and returns its exit code."""
    if not arguments or arguments[0] not in K_COMMANDS:
        print(f"usage: python -m tools {'|'.join(K_COMMANDS)} ...", file=sys.stderr)
        return 2
    return K_COMMANDS[arguments[0]](K_ROOT, arguments[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
