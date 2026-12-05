# apply_settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Adds the Sushi settings the shared tools read to a repository, and writes the agent block into its AGENTS.md.

Usage: python sushisystems/sushisystems-tooling/apply_settings.py ROOT [--alias ALIAS]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent_block import apply_to_agents, apply_to_claude, block_is_current  # noqa: E402
from repository_identity import alias_of  # noqa: E402
from settings_sync import apply_to_settings, unwritten_settings  # noqa: E402

K_EXIT_DONE = 0
K_EXIT_STALE = 1
K_EXIT_USAGE = 2


def main(argv: list[str] | None = None) -> int:
    """Applies the settings, the AGENTS.md block and the CLAUDE.md line to the repository named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--alias", help="the CLI alias; read from sushi-module.toml when omitted, and none for a repository without a CLI")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when the AGENTS.md block is not the one this checkout writes")
    arguments = parser.parse_args(argv)
    if not (arguments.root / "tools" / "settings.py").is_file():
        print("ROOT has no tools/settings.py; create it from the template first", file=sys.stderr)
        return K_EXIT_USAGE
    alias = arguments.alias or alias_of(arguments.root)
    if arguments.check:
        current = block_is_current(arguments.root, alias)
        print("AGENTS.md block: " + ("current" if current else "stale; run without --check"))
        return K_EXIT_DONE if current else K_EXIT_STALE
    print("settings added: " + (", ".join(apply_to_settings(arguments.root)) or "none"))
    for name in unwritten_settings(arguments.root):
        print(f"{name} not written: set it to the product name the licence blocks use")
    print("AGENTS.md block: " + ("written" if apply_to_agents(arguments.root, alias) else "current"))
    print("CLAUDE.md line: " + ("added" if apply_to_claude(arguments.root) else "already there"))
    return K_EXIT_DONE


if __name__ == "__main__":
    sys.exit(main())


if __name__ == "__main__":
    sys.exit(main())
