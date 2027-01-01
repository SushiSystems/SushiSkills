# link_skills.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Links every skill of this checkout into the skill folder of each agent harness, or checks the links.

A link whose skill is gone is removed; a real folder or a foreign link is reported and kept.

Usage: python tools/provision/link_skills.py link|check
"""

from __future__ import annotations

import os
import stat
import sys
from dataclasses import dataclass
from pathlib import Path

K_ROOT = Path(__file__).resolve().parents[2]
K_SKILL_ROOTS: tuple[str, ...] = ("skills", "sushisystems")
K_SKILL_FILE = "SKILL.md"
K_EXIT_CLEAN = 0
K_EXIT_FAULT = 1


@dataclass(frozen=True, slots=True)
class Harness:
    """An agent harness and the folder it loads skills from."""

    name: str
    folder: Path


#: One entry per harness; a new harness is one more entry.
K_HARNESSES: tuple[Harness, ...] = (
    Harness("Claude Code", Path.home() / ".claude" / "skills"),
    Harness("Codex, Gemini CLI, Copilot CLI", Path.home() / ".agents" / "skills"),
    Harness("Antigravity", Path.home() / ".gemini" / "config" / "skills"),
    Harness("Grok Build", Path.home() / ".grok" / "skills"),
)


def skills(root: Path) -> dict[str, Path]:
    """Returns each skill folder under the skill roots, by its name."""
    found = {}
    for name in K_SKILL_ROOTS:
        if not (root / name).is_dir():
            continue
        for folder in sorted((root / name).iterdir()):
            if (folder / K_SKILL_FILE).is_file():
                found[folder.name] = folder.resolve()
    return found


def _is_junction(entry: Path) -> bool:
    """Returns whether an entry is a Windows junction, which Python 3.11 has no method for."""
    try:
        tag = getattr(entry.lstat(), "st_reparse_tag", None)
    except OSError:
        return False
    return tag is not None and tag == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)


def _is_link(entry: Path) -> bool:
    """Returns whether an entry is a symbolic link or a Windows junction."""
    return entry.is_symlink() or _is_junction(entry)


def _points_into(link: Path, root: Path) -> bool:
    """Returns whether a link names a path inside the checkout."""
    return root in link.resolve().parents


def make_link(source: Path, entry: Path) -> None:
    """Makes a directory link: a junction on Windows, which needs no privilege, a symbolic link elsewhere."""
    if os.name == "nt":
        import _winapi  # noqa: PLC0415

        _winapi.CreateJunction(str(source), str(entry))
        return
    os.symlink(source, entry, target_is_directory=True)


def plan(folder: Path, wanted: dict[str, Path], root: Path) -> tuple[list[str], list[str], list[str]]:
    """Returns the skills to link, the stale links to remove and the entries to report, for one folder."""
    missing, stale, blocked = [], [], []
    for name, source in wanted.items():
        entry = folder / name
        if _is_link(entry) and entry.resolve() == source:
            continue
        if _is_link(entry) and _points_into(entry, root):
            stale.append(name)
            missing.append(name)
        elif entry.exists() or _is_link(entry):
            blocked.append(f"{entry} exists and is not this checkout's link")
        else:
            missing.append(name)
    if folder.is_dir():
        for entry in folder.iterdir():
            if entry.name not in wanted and _is_link(entry) and _points_into(entry, root):
                stale.append(entry.name)
    return missing, stale, blocked


def link(harness: Harness, wanted: dict[str, Path], root: Path) -> list[str]:
    """Brings one harness folder in line with the skills; returns what it could not change."""
    missing, stale, blocked = plan(harness.folder, wanted, root)
    harness.folder.mkdir(parents=True, exist_ok=True)
    for name in stale:
        entry = harness.folder / name
        if _is_junction(entry):
            entry.rmdir()
        else:
            entry.unlink()
    for name in missing:
        make_link(wanted[name], harness.folder / name)
    return blocked


def main(argv: list[str] | None = None) -> int:
    """Links the skills into every harness folder, or checks them and names each difference."""
    arguments = sys.argv[1:] if argv is None else argv
    if arguments not in (["link"], ["check"]):
        print("usage: link_skills.py link|check", file=sys.stderr)
        return K_EXIT_FAULT
    wanted = skills(K_ROOT)
    faults = []
    for harness in K_HARNESSES:
        if arguments == ["link"]:
            faults += [f"{harness.name}: {line}" for line in link(harness, wanted, K_ROOT)]
            continue
        missing, stale, blocked = plan(harness.folder, wanted, K_ROOT)
        faults += [f"{harness.name}: {name} is not linked" for name in missing]
        faults += [f"{harness.name}: {name} is a stale link" for name in stale if name not in missing]
        faults += [f"{harness.name}: {line}" for line in blocked]
    for fault in faults:
        print(fault, file=sys.stderr)
    print(f"{len(wanted)} skills, {len(K_HARNESSES)} harness folders, {len(faults)} faults")
    return K_EXIT_FAULT if faults else K_EXIT_CLEAN


if __name__ == "__main__":
    sys.exit(main())
