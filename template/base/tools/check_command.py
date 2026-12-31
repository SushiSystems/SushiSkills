# check_command.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs every checker and every step of steps.toml, and prints only the failures."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path

from tools.backlog.rules import check_backlog
from tools.backlog.store import read_open_ids
from tools.check_crate_layers import check_crate_layers
from tools.check_docs_layout import check_docs_layout
from tools.check_layering import check_layering
from tools.check_logging import check_logging
from tools.check_module_install import check_module_install
from tools.check_repository import check_repository
from tools.check_source_comments import check_source_comments
from tools.check_test_mirror import check_test_mirror
from tools.check_test_modules import check_test_modules
from tools.check_text_files import check_text_files
from tools.check_workflows import check_workflows
from tools.design.rules import check_design
from tools.known_findings import apply_known, read_known, read_previous
from tools.run_steps import load_steps, run_steps
from tools.settings import K_SETTINGS

#: One row per checker; a new checker is a new module and a new row.
K_CHECKERS: tuple[Callable[[Path], list[str]], ...] = (
    check_text_files,
    check_repository,
    check_backlog,
    check_design,
    check_docs_layout,
    check_source_comments,
    check_layering,
    check_crate_layers,
    check_logging,
    check_workflows,
    check_test_mirror,
    check_test_modules,
    check_module_install,
)


def run_checkers(root: Path) -> list[str]:
    """Returns the findings of every checker that the known findings list does not allow."""
    findings = [finding for checker in K_CHECKERS for finding in checker(root)]
    return apply_known(findings, read_known(root), read_open_ids(root), read_previous(root))


def main(root: Path, arguments: list[str]) -> int:
    """Runs the check and returns 1 when a checker or a step failed."""
    parser = argparse.ArgumentParser(prog="python -m tools check")
    parser.parse_args(arguments)
    findings = run_checkers(root)
    for finding in findings:
        print(finding)
    failed = ["checkers"] if findings else []
    failed += run_steps(root, load_steps(root / K_SETTINGS))
    if failed:
        print(f"FAILED: {', '.join(failed)}")
    return 1 if failed else 0
