# check_registry.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that registry.toml gives each skill a layer, each subject one owner and each conformance row a subject.

Usage: python tools/skills/check_registry.py [repository root] [--report] [--rule NAME]
"""

from __future__ import annotations

import datetime
import re
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from registry import K_FORMAT_VERSION, Registry, read_registry  # noqa: E402
from skill_page import sections_of  # noqa: E402
from sushicore.tools.checking.checker import Checker, Issue, run  # noqa: E402

K_CONFORMANCE = Path("skills/project-tools/references/conformance.md")
K_ROW = re.compile(r"^\| (C\d+) \|", re.MULTILINE)
#: The folder whose skills each layer holds.
K_LAYERS = {"doctrine": "skills", "pack": "skills", "company": "sushisystems"}
#: The fields of each kind of subject beside `enforced_by`, which any may have.
K_KINDS = {
    "invariant": frozenset({"owner", "anchor", "kind"}),
    "model-aid": frozenset({"owner", "anchor", "kind", "added", "because"}),
}
K_ENFORCED = "enforced_by"


@dataclass(frozen=True, slots=True)
class Checkout:
    """Holds the registry and what it is compared with: the skills on disk and the conformance rows."""

    root: Path
    registry: Registry
    skills: dict[str, str]
    rows: tuple[str, ...]


def rule_format(checkout: Checkout) -> Iterator[Issue]:
    """Yields an issue for a registry of another format."""
    if checkout.registry.format_version != K_FORMAT_VERSION:
        yield Issue(checkout.registry.path, 1, f"format_version is not {K_FORMAT_VERSION}")


def rule_layer(checkout: Checkout) -> Iterator[Issue]:
    """Yields an issue for each skill without a layer, and each layer of a skill that is not in its folder."""
    layers = checkout.registry.layers
    for name in sorted(checkout.skills.keys() - layers.keys()):
        yield Issue(checkout.registry.path, 1, f"skill {name} has no layer")
    for name, layer in layers.items():
        folder = K_LAYERS.get(layer)
        if folder is None:
            yield Issue(checkout.registry.path, 1, f"{name}: {layer} is none of {', '.join(K_LAYERS)}")
        elif checkout.skills.get(name) != folder:
            yield Issue(checkout.registry.path, 1, f"{name}: a {layer} skill is a folder of {folder}/")


def rule_owner(checkout: Checkout) -> Iterator[Issue]:
    """Yields an issue for a subject whose page does not exist or has no such heading."""
    for subject in checkout.registry.subjects:
        owner, anchor = str(subject.fields.get("owner", "")), subject.fields.get("anchor")
        page = checkout.root / owner
        if not owner or not page.is_file():
            yield Issue(checkout.registry.path, subject.line, f"{subject.name}: no page {owner}")
        elif anchor not in {section.title for section in sections_of(page.read_text(encoding="utf-8"))}:
            yield Issue(checkout.registry.path, subject.line, f"{subject.name}: {owner} has no heading {anchor}")


def rule_kind(checkout: Checkout) -> Iterator[Issue]:
    """Yields an issue for a subject of an unknown kind, or whose fields are not those of its kind."""
    for subject in checkout.registry.subjects:
        wanted = K_KINDS.get(str(subject.fields.get("kind")))
        given = subject.fields.keys() - {K_ENFORCED}
        if wanted is None:
            fault = f"{subject.name}: kind is one of {', '.join(K_KINDS)}"
            yield Issue(checkout.registry.path, subject.line, fault)
        elif given != wanted:
            differ = ", ".join(sorted(given ^ wanted))
            yield Issue(checkout.registry.path, subject.line, f"{subject.name}: missing or misplaced: {differ}")
        elif "added" in wanted and not isinstance(subject.fields["added"], datetime.date):
            yield Issue(checkout.registry.path, subject.line, f"{subject.name}: added is a date")


def rule_conformance(checkout: Checkout) -> Iterator[Issue]:
    """Yields an issue for a conformance row no subject names, and for a named row that does not exist."""
    named: set[str] = set()
    for subject in checkout.registry.subjects:
        rows = subject.fields.get(K_ENFORCED, [])
        named.update(rows if isinstance(rows, list) else [str(rows)])
    for row in sorted(named ^ set(checkout.rows), key=lambda row: (len(row), row)):
        fault = "is no conformance row" if row in named else "has no subject"
        yield Issue(checkout.registry.path, 1, f"{row} {fault}")


def _skills_on_disk(root: Path) -> dict[str, str]:
    """Returns the folder each skill of the checkout is in, by its name."""
    folders = dict.fromkeys(K_LAYERS.values())
    return {page.parent.name: folder for folder in folders for page in (root / folder).glob("*/SKILL.md")}


def collect(paths: list[Path]) -> Iterable[Checkout]:
    """Returns the checkout at each path."""
    return [
        Checkout(root, read_registry(root), _skills_on_disk(root),
                 tuple(K_ROW.findall((root / K_CONFORMANCE).read_text(encoding="utf-8"))))
        for root in paths
    ]


K_CHECKER = Checker(
    description="Checks the registry of skills and subjects.",
    collect=collect,
    rules={
        "rule_format": rule_format,
        "rule_layer": rule_layer,
        "rule_owner": rule_owner,
        "rule_kind": rule_kind,
        "rule_conformance": rule_conformance,
    },
)

if __name__ == "__main__":
    sys.exit(run(K_CHECKER))
