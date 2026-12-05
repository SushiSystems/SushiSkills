# settings_sync.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Adds to a repository's tools/settings.py the shared Sushi settings it lacks."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from repository_identity import K_MANIFEST, module_name_of  # noqa: E402

K_SHARED_NAMES = (
    "K_TOOLING_PACKAGE", "K_TOOLING_MINIMUM_VERSION", "K_TOOLING_SIBLING_SOURCE",
    "K_LICENSE_HOLDER", "K_LICENSE_COMPANY", "K_LICENSE_SITE", "K_LICENSE_OPEN_LINES",
    "K_LICENSE_CLOSED_LINES", "K_LICENSE_OPEN_BOX_LINES", "K_LICENSE_CLOSED_BOX_LINES", "K_TEST_TIMES",
)
K_LOGGER_NAMES = ("K_LOGGER_MACRO_PREFIX", "K_LOGGER_NAMESPACE", "K_LOGGER_C_PREFIX")
K_LOGGER_MODULE = "sushilog"
K_PROJECT_NAME = "K_LICENSE_PROJECT"
K_MODULE_SETTINGS = (
    ("K_MODULE_DEPENDENCY_FILE", "cli/sushistack.deps.toml"),
    ("K_MODULE_HEADINGS", ("## Standalone", "## With SushiHub")),
    ("K_MODULE_WORKSPACE_READ",
     r"\bhub (?:install|add|link|doctor|status|pin)\b|SUSHISTACK_HOME|\.sushistack\b|workspace\.toml"),
)


def _upstream_values(names: tuple[str, ...]) -> dict[str, object]:
    """Returns the values shared_settings.py gives to the named shared Sushi constants."""
    import shared_settings  # noqa: PLC0415

    return {name: getattr(shared_settings, name) for name in names}


def missing_settings(text: str, module: str | None) -> list[tuple[str, object]]:
    """Returns the Sushi constants a settings file does not define yet, with their values.

    *module* is the name the repository's module manifest gives, or None without a manifest.
    ``K_MODULE_MANIFEST`` is wanted only with a manifest, and the ``K_LOGGER_*`` constants in every
    repository but SushiLog, which defines the names they point to.
    """
    logger = () if module == K_LOGGER_MODULE else K_LOGGER_NAMES
    manifest = [("K_MODULE_MANIFEST", K_MANIFEST)] if module is not None else []
    wanted = [*_upstream_values((*K_SHARED_NAMES, *logger)).items(), *manifest, *K_MODULE_SETTINGS]
    return [(name, value) for name, value in wanted if not defines(text, name)]


def defines(text: str, name: str) -> bool:
    """Returns whether a settings text assigns the constant *name* at the start of a line."""
    return re.search(rf"^{name}\b", text, re.MULTILINE) is not None


def unwritten_settings(root: Path) -> list[str]:
    """Returns the Sushi constants a repository's settings file lacks and the run cannot write.

    ``K_LICENSE_PROJECT`` is one whenever it is missing: it is the cased product name the licence
    blocks use, which no file the run reads holds.
    """
    text = (root / "tools" / "settings.py").read_text(encoding="utf-8")
    return [] if defines(text, K_PROJECT_NAME) else [K_PROJECT_NAME]


def apply_to_settings(root: Path) -> list[str]:
    """Appends the missing Sushi constants to a repository's settings file and returns their names."""
    path = root / "tools" / "settings.py"
    text = path.read_text(encoding="utf-8")
    added = missing_settings(text, module_name_of(root))
    if added:
        body = "".join(f"{name} = {value!r}\n" for name, value in added)
        path.write_text(text.rstrip("\n") + "\n" + body, encoding="utf-8", newline="\n")
    return [name for name, _ in added]
