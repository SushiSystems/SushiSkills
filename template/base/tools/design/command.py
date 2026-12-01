# command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Parses `python -m tools design <command>` and prints what each command answers."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tools.design.rules import check_design
from tools.design.topic import K_DESIGN, owner_of, read_topics


def main(root: Path, arguments: list[str]) -> int:
    """Runs one design command and returns its exit code."""
    options = _parser().parse_args(arguments)
    topics = read_topics(root)
    if options.command == "list":
        for topic in topics:
            print(f"{topic.name}: {topic.status}")
        return 0
    if options.command == "show":
        found = [topic for topic in topics if topic.name == options.topic]
        if not found:
            print(f"error: no topic {options.topic} under {K_DESIGN}", file=sys.stderr)
            return 1
        print("\n".join(found[0].lines))
        return 0
    if options.command == "owner":
        owner = owner_of(topics, options.path)
        print(owner.name if owner else f"none: no topic owns {options.path}")
        return 0
    findings = check_design(root)
    for finding in findings:
        print(finding)
    return 1 if findings else 0


def _parser() -> argparse.ArgumentParser:
    """Returns the parser of every design command."""
    parser = argparse.ArgumentParser(
        prog="python -m tools design", description=f"Reads and checks {K_DESIGN}/."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="every topic and its status")
    commands.add_parser("show", help="one topic's document").add_argument("topic")
    commands.add_parser("owner", help="the topic that owns a path").add_argument("path")
    commands.add_parser("check", help="check every topic; exits 1 on a finding")
    return parser
