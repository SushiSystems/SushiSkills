# settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the settings of one repository that the shared checkers read.

The settings every Sushi repository shares come from sushisystems-tooling/shared_settings.py.

The shared tools sync writes this file only when a repository has none, and never overwrites it.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sushisystems" / "sushisystems-tooling"))

from shared_settings import (  # noqa: E402
    K_TOOLING_PACKAGE,
    K_TOOLING_MINIMUM_VERSION,
    K_TOOLING_SIBLING_SOURCE,
    K_LICENSE_HOLDER,
    K_LICENSE_COMPANY,
    K_LICENSE_SITE,
    K_LICENSE_OPEN_LINES,
    K_LICENSE_CLOSED_LINES,
    K_LICENSE_OPEN_BOX_LINES,
    K_LICENSE_CLOSED_BOX_LINES,
    K_LOGGER_MACRO_PREFIX,
    K_LOGGER_NAMESPACE,
    K_LOGGER_C_PREFIX,
    K_TEST_TIMES,
)

K_TIER_ORDER: tuple[str, ...] = ()
K_DOMAIN_TIERS: tuple[str, ...] = ()
K_SAME_TIER_EDGES: frozenset[tuple[str, str]] = frozenset()
K_MODULE_FUNCTION = ""
K_PUBLIC_DEPENDS = "DEPENDS"
K_PRIVATE_DEPENDS = "PRIVATE_DEPENDS"
K_INTERNAL_MARK = "INTERNAL"
K_PRIVATE_DEPENDS_ALSO: tuple[str, ...] = ()
K_CLOSED = False
K_MACRO_PREFIXES: tuple[str, ...] = ()
K_LOG_PREFIX = ""
K_CONSOLE_PATHS: tuple[str, ...] = ()
K_DESIGN_TOPICS = True
K_FOLDER_CEILING = 60
K_CLOSED_GRACE_DAYS = 0
K_AGNOSTIC_PATHS: tuple[str, ...] = ("skills", "claude")
K_AGNOSTIC_TERMS = "sushisystems/sushisystems-specific/terms.txt"
K_TECHNOLOGY_EXEMPT: tuple[str, ...] = ("skills/gpu-development", "skills/unity-project-layout", "skills/humanizer")
K_MODULE_MANIFEST = ""
K_LICENSE_PROJECT = "SushiSkills"
K_EXTRA_TEST_FOLDERS: tuple[str, ...] = ()
K_DOCS_FOLLOW_SINCE = "b02fc984e14c92e24e4cde55c043059a76e0f6e1"
K_TEST_VALUE_SINCE = "f4c74c8e137bb2a825239767debe72035435e33c"
K_TEST_ADDITIONS_SINCE = "f4c74c8e137bb2a825239767debe72035435e33c"
#: Skills over their budget in check_skill_budget.py, each held to its size: the root skill is the text the owner brought back.
K_SKILL_WORD_CEILINGS: dict[str, int] = {"skills/sushiskills/SKILL.md": 495}
#: A fix or feature commit stages a test or says `Tests: none (<reason>)`; read by the commit-msg hook.
K_TESTS_LINE = False
K_MODULE_DEPENDENCY_FILE = 'cli/sushistack.deps.toml'
K_MODULE_HEADINGS = ('## Standalone', '## With SushiHub')
K_MODULE_WORKSPACE_READ = '\\bhub (?:install|add|link|doctor|status|pin)\\b|SUSHISTACK_HOME|\\.sushistack\\b|workspace\\.toml'
