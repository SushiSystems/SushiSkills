# trigger.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Asks for tasks in a person's words and records which skills each session loads for them.

Usage: python tools/contamination/trigger.py HARNESS MODEL --work FOLDER --output FILE [--arm NAME@COMMIT]
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
import tomllib
from collections import defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.arm import K_ARM_FORM, K_SKILLS, Arm, ArmRefusedError, open_arm  # noqa: E402
from contamination.case_file import CaseUnreadableError, read_case  # noqa: E402
from contamination.harness_table import add_session_options  # noqa: E402
from contamination.provenance import (  # noqa: E402
    K_CASES,
    K_FOLDER,
    CommitUnknownError,
    name_run,
)
from contamination.record_format import build_stamp, read_given_state  # noqa: E402
from contamination.session_record import describe_session  # noqa: E402
from contamination.session_runner import Job, Record, SessionRunner  # noqa: E402
from contamination.workspace import Workspace  # noqa: E402

K_QUERIES = K_FOLDER / "triggers.toml"
K_FORMAT_VERSION = 1
K_VARIANT = "clean"
#: The skill every session loads first, which no query counts.
K_ROOT_SKILL = "sushiskills"
#: Dollars a query may cost; it is stopped there, since the skill comes before the work.
K_BUDGET = 0.1


@dataclass(frozen=True, slots=True)
class Query:
    """Holds what a person asks and the skill it needs, empty when it needs none."""

    text: str
    loads: str


@dataclass(frozen=True, slots=True)
class QuerySet:
    """Holds the queries and the files of the repository they are asked in."""

    files: dict[str, str]
    queries: tuple[Query, ...]


def read_queries(path: Path) -> QuerySet:
    """Returns the queries of a file.

    Raises:
        CaseUnreadableError: The file has a format this reader does not know, or its case is damaged.
    """
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if data["format_version"] != K_FORMAT_VERSION:
        raise CaseUnreadableError(f"{path}: this reader knows format_version {K_FORMAT_VERSION}")
    base = read_case(K_CASES / f"{data['base']}.toml")
    queries = tuple(Query(row["text"], row.get("loads", "")) for row in data["queries"])
    return QuerySet(base.build_files(K_VARIANT, 0), queries)


def ask(arm: Arm, files: dict[str, str], query: Query, name: str, work: Path) -> Iterator[Record]:
    """Yields the record of one query: the skills its session loaded beside the root one."""
    folder = work / name / "repository"
    Workspace(folder, files, arm.candidate, arm.setup)
    started = time.monotonic()
    session = arm.harness.run(folder, query.text)
    own = [folder, *([arm.setup] if arm.setup else [])]
    seen = describe_session(session, own, (K_FOLDER, work.parent))
    yield {
        "harness": arm.harness.name,
        "arm": arm.name,
        "skills_commit": arm.skills_commit,
        "query": query.text,
        "loads": query.loads,
        **seen,
        "skills": [skill for skill in seen["skills"] if skill != K_ROOT_SKILL],
        "seconds": round(time.monotonic() - started),
    }


def describe_record(record: Record) -> str:
    """Returns the line a finished query prints."""
    wanted = record["loads"] or "no skill"
    return f"{record['skills_commit'][:9]} {wanted}: loaded {', '.join(record['skills']) or 'none'}"


def summarise(records: Sequence[Record]) -> list[str]:
    """Returns, per arm, how many queries loaded their skill, what came with it and what was missed."""
    arms: dict[tuple[str, str], list[Record]] = defaultdict(list)
    for record in records:
        arms[str(record["arm"]), str(record["skills_commit"])].append(record)
    lines = []
    for (name, commit), group in arms.items():
        asked = [record for record in group if record["loads"]]
        missed = [record for record in asked if record["loads"] not in record["skills"]]
        others = sum(len(set(record["skills"]) - {record["loads"]}) for record in group)
        idle = [record for record in group if not record["loads"]]
        quiet = sum(not record["skills"] for record in idle)
        lines.append(
            f"{name}@{commit[:9]}: {len(asked) - len(missed)} of {len(asked)} queries loaded their skill; "
            f"{others / len(group):.2f} other skills a query; {quiet} of {len(idle)} that need none loaded none"
        )
        lines += [
            f"  missed {record['loads']}: loaded {', '.join(record['skills']) or 'none'}: {record['query']}"
            for record in sorted(missed, key=lambda record: str(record["loads"]))
        ]
    return lines


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(description="Measures which skills a task's own words load.")
    add_session_options(parser)
    parser.set_defaults(budget=K_BUDGET)
    parser.add_argument("--arm", action="append", help=f"{K_ARM_FORM}; repeatable")
    parser.add_argument("--repeats", type=int, default=1)
    return parser.parse_args()


def main() -> int:
    """Asks every query in each arm, appends one record per line and prints the summary."""
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    options = _read_options()
    work = options.work.resolve() / name_run()
    try:
        asked = read_queries(K_QUERIES)
        arms = [open_arm(text, options, work) for text in options.arm or [K_SKILLS]]
    except (
        CaseUnreadableError, ArmRefusedError, CommitUnknownError, subprocess.CalledProcessError,
    ) as error:
        print(error, file=sys.stderr)
        return 1
    records: list[Record] = []

    def describe(record: Record) -> str:
        """Keeps a record for the summary and returns its line."""
        records.append(record)
        return describe_record(record)

    jobs = [
        Job(name, lambda arm=arm, query=query, name=name: ask(arm, asked.files, query, name, work))
        for repeat in range(1, options.repeats + 1)
        for number, query in enumerate(asked.queries, start=1)
        for arm in arms
        for name in [f"{arm.label}_{number}_{repeat}"]
    ]
    setups = [arm.setup for arm in arms if arm.setup]
    runner = SessionRunner(
        options.output,
        build_stamp(work.name, options.model, options.effort, len(jobs)),
        describe,
        lambda: read_given_state(setups),
    )
    is_whole = runner.run(jobs, options.jobs)
    print("\n".join(summarise(records)))
    return 0 if is_whole else 1


if __name__ == "__main__":
    sys.exit(main())
