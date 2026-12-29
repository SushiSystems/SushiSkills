# check_crate_layers.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that each crate of the workspace depends only on crates its tier may depend on."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tools.cargo_workspace import Package, read_packages
from tools.finding import format_finding
from tools.settings import K_SETTINGS, read_table

K_SETTINGS_TABLE = "crate_layers"


@dataclass(frozen=True, slots=True)
class Crate:
    """Holds one workspace crate: its name, its tier and the line of each dependency."""

    name: str
    manifest: str
    tier: str
    depends: Mapping[str, int]


@dataclass(frozen=True, slots=True)
class Layers:
    """Holds the tiers, lowest first, and the edges the settings name besides them."""

    order: tuple[str, ...]
    allowed: frozenset[tuple[str, str]]

    def permits(self, crate: Crate, target: Crate) -> bool:
        """Returns whether a crate may depend on another."""
        if (crate.name, target.name) in self.allowed:
            return True
        return self.order.index(target.tier) < self.order.index(crate.tier)


def read_layers(root: Path) -> Layers | None:
    """Returns the tiers `[crate_layers]` sets, or None when the repository sets none."""
    table = read_table(root, K_SETTINGS_TABLE)
    if not table:
        return None
    allowed = frozenset((edge[0], edge[1]) for edge in table.get("allow", []))
    return Layers(tuple(table.get("order", [])), allowed)


def read_crates(root: Path) -> dict[str, Crate]:
    """Returns every crate of the workspace by package name."""
    crates = (_read_crate(package) for package in read_packages(root))
    return {crate.name: crate for crate in crates}


def rule_known_tier(crates: Mapping[str, Crate], layers: Layers) -> Iterator[str]:
    """Yields a finding for each crate in a folder that is no tier."""
    for crate in crates.values():
        if crate.tier not in layers.order:
            message = f"{crate.name} is in no tier of [{K_SETTINGS_TABLE}]"
            yield format_finding(crate.manifest, 1, "rule_known_tier", message)


def rule_crate_edge(crates: Mapping[str, Crate], layers: Layers) -> Iterator[str]:
    """Yields a finding for each dependency that neither goes down a tier nor is named."""
    for crate, target, line in _edges(crates):
        if {crate.tier, target.tier} <= set(layers.order) and not layers.permits(crate, target):
            message = f"{crate.name} ({crate.tier}) may not use {target.name} ({target.tier})"
            yield format_finding(crate.manifest, line, "rule_crate_edge", message)


def rule_named_edge_exists(crates: Mapping[str, Crate], layers: Layers) -> Iterator[str]:
    """Yields a finding for each named edge no manifest has, so the list only shrinks."""
    edges = {(crate.name, target.name) for crate, target, _ in _edges(crates)}
    for source, target_name in sorted(layers.allowed - edges):
        message = f"{source} does not depend on {target_name}; take the edge out"
        yield format_finding(K_SETTINGS, 1, "rule_named_edge_exists", message)


K_RULES: tuple[Callable[[Mapping[str, Crate], Layers], Iterator[str]], ...] = (
    rule_known_tier,
    rule_crate_edge,
    rule_named_edge_exists,
)


def check_crate_layers(root: Path) -> list[str]:
    """Returns the findings of every rule over the workspace's dependency graph."""
    layers = read_layers(root)
    if layers is None:
        return []
    crates = read_crates(root)
    return [finding for rule in K_RULES for finding in rule(crates, layers)]


def _edges(crates: Mapping[str, Crate]) -> Iterator[tuple[Crate, Crate, int]]:
    """Yields each dependency of a crate on another crate of the workspace, with its line."""
    for crate in crates.values():
        for name, line in crate.depends.items():
            if name in crates:
                yield crate, crates[name], line


def _read_crate(package: Package) -> Crate:
    """Returns one crate; dev and build dependencies are not part of what it ships."""
    manifest = package.table
    tables: list[dict[str, Any]] = [manifest.get("dependencies", {})]
    tables += [target.get("dependencies", {}) for target in manifest.get("target", {}).values()]
    depends = {
        _package_name(written, value): _line_of(package.text, written)
        for table in tables
        for written, value in table.items()
    }
    parts = package.folder.split("/")
    # A layered workspace keeps its crates at `modules/<tier>/<crate>`.
    tier = parts[1] if len(parts) > 2 else ""
    return Crate(manifest["package"]["name"], package.manifest, tier, depends)


def _package_name(written: str, value: object) -> str:
    """Returns the package a dependency line names, which `package = ` may rename."""
    return str(value.get("package", written)) if isinstance(value, dict) else written


def _line_of(text: str, written: str) -> int:
    """Returns the line a dependency is written on, or 1 when it is a table of its own."""
    starts = (f"{written} ", f"{written}=", f"{written}.")
    lines = enumerate(text.splitlines(), 1)
    return next((number for number, line in lines if line.startswith(starts)), 1)
