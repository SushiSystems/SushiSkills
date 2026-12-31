# budget.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Judges test times against each size's timeout and budget, with the exemptions file."""

from __future__ import annotations

import argparse
import tomllib
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.backlog.store import read_open_ids
from tools.finding import format_finding
from tools.junit import K_SIZES, CaseTime, read_junit
from tools.text_files import read_text

#: The timeout that ends a hung case, per size (the `testing` skill).
K_TIMEOUTS = {"small": 1.0, "medium": 10.0, "large": 120.0}
#: The time a passing case is held to, per size (the `testing` skill, "Budgets").
K_BUDGETS = {"small": 0.1, "medium": 5.0, "large": 30.0}
K_PRE_MERGE_S = 600.0
K_PRE_MERGE_SIZES = ("small", "medium")
K_EXEMPTIONS = "tests/budget_exemptions.toml"


@dataclass(frozen=True, slots=True)
class Exemption:
    """Holds one test allowed over its budget and the open entry that will bring it under."""

    test: str
    backlog: str


@dataclass(frozen=True, slots=True)
class Run:
    """Holds what a judgement reads: where the times came from, the times and the exemptions."""

    source: str
    cases: tuple[CaseTime, ...]
    exemptions: tuple[Exemption, ...]
    open_ids: frozenset[str]

    def exemption_of(self, name: str) -> Exemption | None:
        """Returns the exemption of a case, if it has one."""
        return next((e for e in self.exemptions if e.test == name), None)


def rule_sized(run: Run) -> Iterator[str]:
    """Yields a finding for each case whose size is unknown."""
    for case in run.cases:
        if case.size not in K_SIZES:
            sizes = ", ".join(K_SIZES)
            yield _issue(run, "rule_sized", f"{case.name} has no size; name one of {sizes}")


def rule_timeout(run: Run) -> Iterator[str]:
    """Yields a finding for each case that ran past its size's timeout."""
    for case in run.cases:
        limit = K_TIMEOUTS.get(case.size)
        if limit is not None and case.seconds > limit:
            message = (
                f"{case.name} took {case.seconds:.3f} s, "
                f"past the {case.size} timeout of {limit:g} s"
            )
            yield _issue(run, "rule_timeout", message)


def rule_budget(run: Run) -> Iterator[str]:
    """Yields a finding for each case over its size's budget that no exemption names."""
    for case in run.cases:
        limit = K_BUDGETS.get(case.size)
        if limit is not None and case.seconds > limit and run.exemption_of(case.name) is None:
            message = (
                f"{case.name} took {case.seconds:.3f} s, "
                f"over the {case.size} budget of {limit:g} s"
            )
            yield _issue(run, "rule_budget", message)


def rule_exemption_earned(run: Run) -> Iterator[str]:
    """Yields a finding for an exempted case now under half its budget, so the list only shrinks."""
    for case in run.cases:
        limit = K_BUDGETS.get(case.size)
        if limit is not None and run.exemption_of(case.name) and case.seconds < limit / 2:
            message = (
                f"{case.name} takes {case.seconds:.3f} s, "
                "under half its budget; drop its exemption"
            )
            yield _issue(run, "rule_exemption_earned", message)


def rule_exemption_open(run: Run) -> Iterator[str]:
    """Yields a finding for an exemption whose backlog entry is not open."""
    for exemption in run.exemptions:
        if exemption.backlog not in run.open_ids:
            message = f"{exemption.test} is exempted by {exemption.backlog}, which is not open"
            yield _issue(run, "rule_exemption_open", message)


def rule_pre_merge(run: Run) -> Iterator[str]:
    """Yields a finding when the small and medium cases together pass the pre-merge budget."""
    total = sum(case.seconds for case in run.cases if case.size in K_PRE_MERGE_SIZES)
    if total > K_PRE_MERGE_S:
        message = (
            f"small and medium tests took {total:.1f} s, "
            f"over the run budget of {K_PRE_MERGE_S:g} s"
        )
        yield _issue(run, "rule_pre_merge", message)


K_RULES: tuple[Callable[[Run], Iterator[str]], ...] = (
    rule_sized,
    rule_timeout,
    rule_budget,
    rule_exemption_earned,
    rule_exemption_open,
    rule_pre_merge,
)


def judge(run: Run) -> list[str]:
    """Returns the findings of every rule over a run."""
    return [finding for rule in K_RULES for finding in rule(run)]


def parse_exemptions(text: str) -> tuple[Exemption, ...]:
    """Returns the exemptions of an exemptions file's text."""
    rows = tomllib.loads(text).get("exemption", [])
    return tuple(Exemption(str(row["test"]), str(row["backlog"])) for row in rows)


def read_exemptions(path: Path) -> tuple[Exemption, ...]:
    """Returns the exemptions of a file, none when it is absent."""
    return parse_exemptions(read_text(path)) if path.is_file() else ()


def judge_cases(root: Path, source: str, cases: Sequence[CaseTime], exemptions: Path) -> list[str]:
    """Returns the findings over cases, with the repository's exemptions and open entries."""
    return judge(Run(source, tuple(cases), read_exemptions(exemptions), read_open_ids(root)))


def main(root: Path, arguments: list[str]) -> int:
    """Judges JUnit files and returns 1 when a case or an exemption breaks a rule."""
    parser = argparse.ArgumentParser(prog="python -m tools budget")
    parser.add_argument("junit", nargs="+", type=Path, help="JUnit XML files of one run")
    parser.add_argument("--size", choices=K_SIZES, default="", help="the size of unsized cases")
    parser.add_argument("--exemptions", type=Path, default=root / K_EXEMPTIONS)
    options = parser.parse_args(arguments)
    cases = [case for path in options.junit for case in read_junit(path, options.size)]
    source = options.junit[0].as_posix()
    findings = judge_cases(root, source, cases, options.exemptions)
    for finding in findings:
        print(finding)
    return 1 if findings else 0


def _issue(run: Run, rule: str, message: str) -> str:
    """Formats one finding of a run."""
    return format_finding(run.source, 1, rule, message)
