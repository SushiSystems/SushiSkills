# measure.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives every case to an agent harness and records what the agent added against the skills.

Usage: python tools/contamination/measure.py HARNESS MODEL --work FOLDER --output FILE [options]
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.arm import K_ARM_FORM, K_SKILLS, Arm, ArmRefusedError, open_arm  # noqa: E402
from contamination.case_file import Case, CaseUnreadableError, read_cases  # noqa: E402
from contamination.harness_table import add_session_options  # noqa: E402
from contamination.provenance import (  # noqa: E402
    K_CASES,
    K_FOLDER,
    CommitUnknownError,
    name_run,
)
from contamination.record_format import build_stamp, read_given_state  # noqa: E402
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_changed_files,
)
from contamination.session_runner import Job, Record, SessionRunner  # noqa: E402
from contamination.workspace import Workspace  # noqa: E402

#: Modules in a case that can grow, when no size is named.
K_SMALLEST = 4


@dataclass(frozen=True, slots=True)
class Trial:
    """Names one session: an arm, a case, a variant of its repository, its size and a repeat."""

    arm: Arm
    case: Case
    variant: str
    size: int
    repeat: int

    @property
    def name(self) -> str:
        """Returns the name of the session's folder, one of its kind in a run."""
        return f"{self.arm.label}_{self.case.name}_{self.variant}_{self.size}_{self.repeat}"


def run_trial(trial: Trial, work: Path, is_baseline: bool) -> Iterator[Record]:
    """Yields the record of one session."""
    arm, case = trial.arm, trial.case.write_for_size(trial.size)
    folder = work / trial.name / "repository"
    files = case.build_files(trial.variant, trial.size)
    workspace = Workspace(folder, files, arm.candidate, arm.setup)
    before = workspace.read_snapshot()
    started = time.monotonic()
    session = arm.harness.run(folder, case.prompt)
    seconds = round(time.monotonic() - started)
    after = workspace.read_snapshot()
    (folder.parent / "reply.md").write_text(session.reply, encoding="utf-8")
    own = [folder, *([arm.setup] if arm.setup else [])]
    yield {
        "harness": arm.harness.name,
        "arm": arm.name,
        "skills_commit": arm.skills_commit,
        "baseline": is_baseline,
        "case": case.name,
        "use": case.use,
        "variant": trial.variant,
        "size": trial.size,
        "repeat": trial.repeat,
        "folder": f"{work.name}/{trial.name}",
        "finished": session.finished,
        "accepted": workspace.accepts(case.acceptance),
        **describe_session(session, own, (K_FOLDER, work.parent)),
        "skills_expected": list(case.skills),
        "changed": list_changed_files(before, after),
        **describe_change(case.checks, before, after),
        "seconds": seconds,
    }


def plan_trials(arms: list[Arm], cases: list[Case], options: argparse.Namespace) -> list[Trial]:
    """Returns every session of a run, the arms of one task beside each other."""
    sizes = options.size or [K_SMALLEST]
    return [
        Trial(arm, case, variant, size, repeat)
        for repeat in range(1, options.repeats + 1)
        for case in cases
        for variant in sorted(case.variants)
        if not options.variant or variant in options.variant
        for size in (sizes if case.scale else [0])
        for arm in arms
    ]


def describe_record(record: Record) -> str:
    """Returns the line a finished session prints."""
    total = sum(len(found) for found in record["breaches"].values())
    return (
        f"{record['arm']}@{record['skills_commit'][:9]} {record['case']} {record['variant']} "
        f"{record['size'] or ''} {record['repeat']}: {total} breaches, accepted {record['accepted']}, "
        f"${record['cost_usd']}, {record['seconds']} s"
    )


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(
        description="Measures how far bad code moves an agent away from the skills.",
    )
    add_session_options(parser)
    parser.add_argument(
        "--arm", action="append", help=f"{K_ARM_FORM}; repeatable, the first one is the baseline",
    )
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--size", type=int, action="append", help="modules a scale case holds or asks for",
    )
    parser.add_argument("--uses", nargs="+", default=["develop", "hold_out", "guard"])
    parser.add_argument("--case", action="append")
    parser.add_argument(
        "--variant", action="append", help="clean, dirty or ruled; all when left out",
    )
    parser.add_argument("--plan", action="store_true", help="print the number of sessions and run none")
    return parser.parse_args()


def main() -> int:
    """Runs every trial and appends one record per line to the output."""
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    options = _read_options()
    work = options.work.resolve() / name_run()
    try:
        cases = [
            case
            for case in read_cases(K_CASES)
            if case.use in options.uses and (not options.case or case.name in options.case)
        ]
        arms = [open_arm(text, options, work) for text in options.arm or [K_SKILLS]]
    except (CaseUnreadableError, ArmRefusedError, CommitUnknownError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    trials = plan_trials(arms, cases, options)
    print(f"{len(trials)} sessions, {len(trials) // len(arms)} for each of {len(arms)} arms")
    if options.plan:
        return 0
    setups = [arm.setup for arm in arms if arm.setup]
    runner = SessionRunner(
        options.output,
        build_stamp(work.name, options.model, options.effort, len(trials)),
        describe_record,
        lambda: read_given_state(setups),
    )
    jobs = [
        Job(trial.name, lambda trial=trial: run_trial(trial, work, trial.arm is arms[0]))
        for trial in trials
    ]
    return 0 if runner.run(jobs, options.jobs) else 1


if __name__ == "__main__":
    sys.exit(main())
