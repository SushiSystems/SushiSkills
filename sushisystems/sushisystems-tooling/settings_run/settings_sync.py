# settings_sync.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Adds to a repository's tools/settings.py the shared Sushi settings it lacks."""

from __future__ import annotations

import ast
from collections.abc import Iterator, Mapping
from pathlib import Path

from .repository_identity import K_MANIFEST, module_name_of, tooling_version_of

K_SHARED_NAMES = (
    "K_TOOLING_PACKAGE", "K_TOOLING_MINIMUM_VERSION", "K_TOOLING_SIBLING_SOURCE",
    "K_LICENSE_HOLDER", "K_LICENSE_COMPANY", "K_LICENSE_SITE", "K_LICENSE_OPEN_LINES",
    "K_LICENSE_CLOSED_LINES", "K_LICENSE_OPEN_BOX_LINES", "K_LICENSE_CLOSED_BOX_LINES", "K_TEST_TIMES",
)
K_LOGGER_NAMES = ("K_LOGGER_MACRO_PREFIX", "K_LOGGER_NAMESPACE", "K_LOGGER_C_PREFIX")
K_LOGGER_MODULE = "sushilog"
K_PROJECT_NAME = "K_LICENSE_PROJECT"
K_TOOLING_NAME = "K_TOOLING_PACKAGE"
K_TOOLING_MINIMUM = "K_TOOLING_MINIMUM_VERSION"
K_MODULE_SETTINGS = (
    ("K_MODULE_DEPENDENCY_FILE", "cli/sushistack.deps.toml"),
    ("K_MODULE_HEADINGS", ("## Standalone", "## With SushiHub")),
    ("K_MODULE_WORKSPACE_READ",
     r"\bhub (?:install|add|link|doctor|status|pin)\b|SUSHISTACK_HOME|\.sushistack\b|workspace\.toml"),
)


def missing_settings(text: str, module: str | None, shared: Mapping[str, object]) -> list[tuple[str, object]]:
    """Returns the Sushi constants a settings file does not define yet, with their values.

    *module* is the name the repository's module manifest gives, or None without a manifest, and *shared*
    holds the constants every repository shares, by name.
    ``K_MODULE_MANIFEST`` is wanted only with a manifest, and the ``K_LOGGER_*`` constants in every
    repository but SushiLog, which defines the names they point to.
    """
    logger = () if module == K_LOGGER_MODULE else K_LOGGER_NAMES
    manifest = [("K_MODULE_MANIFEST", K_MANIFEST)] if module is not None else []
    wanted = [*((name, shared[name]) for name in (*K_SHARED_NAMES, *logger)), *manifest, *K_MODULE_SETTINGS]
    held = defined_names(text)
    return [(name, value) for name, value in wanted if name not in held]


def _bound_names(node: ast.stmt) -> Iterator[str]:
    """Yields each name a statement at the top of a module binds by an assignment or an import."""
    if isinstance(node, ast.Assign):
        yield from (target.id for target in node.targets if isinstance(target, ast.Name))
    elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
        yield node.target.id
    elif isinstance(node, ast.Import | ast.ImportFrom):
        yield from (alias.asname or alias.name for alias in node.names)


def defined_names(text: str) -> frozenset[str]:
    """Returns the names a settings text gives a value to, by an assignment or an import."""
    return frozenset(name for node in ast.parse(text).body for name in _bound_names(node))


def unwritten_settings(root: Path) -> list[str]:
    """Returns the Sushi constants a repository's settings file lacks and the run cannot write.

    ``K_LICENSE_PROJECT`` is one whenever it is missing: it is the cased product name the licence
    blocks use, which no file the run reads holds.
    """
    text = (root / "tools" / "settings.py").read_text(encoding="utf-8")
    return [] if K_PROJECT_NAME in defined_names(text) else [K_PROJECT_NAME]


def apply_to_settings(root: Path, shared: Mapping[str, object]) -> list[str]:
    """Appends the missing Sushi constants to a repository's settings file and returns their names.

    The lowest tooling release is the one the repository's own CLI requires, and *shared* gives it only
    where there is no CLI.
    """
    path = root / "tools" / "settings.py"
    text = path.read_text(encoding="utf-8")
    required = tooling_version_of(root, str(shared[K_TOOLING_NAME]))
    values = {**shared, K_TOOLING_MINIMUM: required} if required is not None else shared
    added = missing_settings(text, module_name_of(root), values)
    if added:
        body = "".join(f"{name} = {value!r}\n" for name, value in added)
        path.write_text(text.rstrip("\n") + "\n" + body, encoding="utf-8", newline="\n")
    return [name for name, _ in added]
