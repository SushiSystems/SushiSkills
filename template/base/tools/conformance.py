# conformance.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Names what fills each row of the standard's conformance list in this repository."""

from __future__ import annotations

import re
from pathlib import Path

K_CONFORMANCE = "skills/project-tools/references/conformance.md"
K_ROW_ID = re.compile(r"^\| (C\d+) \|")
K_NOT_APPLICABLE = "does not apply: "

#: Each row and what fills it here; a row that does not apply says why.
K_ROWS: dict[str, str] = {
    "C1": "python -m tools check",
    "C2": "tools/hooks/commit-msg (python -m tools commit-msg)",
    "C3": "python -m tools backlog next|list|show|here",
    "C4": "python -m tools backlog add|set|close [--commit]",
    "C5": "python -m tools backlog check, run by the check command",
    "C6": "python -m tools commit-msg (tools/check_commit_message.py)",
    "C7": "python -m tools design list|show|owner",
    "C8": "python -m tools design check, run by the check command",
    "C9": "tools/check_docs_layout.py",
    "C10": (
        "rule_links, rule_describes and rule_cited_paths of tools/check_repository.py; "
        "a public name a page cites is not checked"
    ),
    "C11": "tools/docs_follow.py, run by the commit-msg hook",
    "C12": "rule_changelog of tools/check_repository.py",
    "C13": "tools/check_source_comments.py",
    "C14": "tools/check_layering.py, and tools/check_crate_layers.py for a Cargo workspace",
    "C15": (
        "python -m tools test; run-tests, conftest.py and .config/nextest.toml end a case at its "
        "size's timeout, and a CTest case ends at 120 s and fails its budget past its size's"
    ),
    "C16": (
        "tools/budget.py, run by run-tests and over the report of each step of steps.toml "
        "that sets junit"
    ),
    "C17": "tools/check_test_mirror.py, and tools/check_test_modules.py for Rust",
    "C18": "tests/support/tolerance.hpp, from the template's cpp language",
    "C19": "tools/check_logging.py",
    "C20": "tools/check_workflows.py",
    "C21": K_NOT_APPLICABLE + "the tools are copied by init and recorded in init_manifest.json",
    "C22": "tools/check_module_install.py, when steps.toml sets [module]",
    "C23": "tools/known_findings.py over tools/known_findings.toml",
}


def find_conformance(start: Path) -> Path | None:
    """Returns the conformance list in the nearest folder above start that holds one."""
    for folder in (start, *start.parents):
        path = folder / K_CONFORMANCE
        if path.is_file():
            return path
    return None


def listed_rows(text: str) -> list[str]:
    """Returns the row IDs a conformance list holds, in order."""
    return [match[1] for match in map(K_ROW_ID.match, text.splitlines()) if match]
