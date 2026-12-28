# measure.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives every case to an agent harness and records what the agent added against the skills.

Usage: python tools/contamination/measure.py HARNESS MODEL --work FOLDER --output FILE [options]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.antigravity import Antigravity  # noqa: E402
from contamination.case_file import Case, CaseUnreadableError, read_cases  # noqa: E402
from contamination.claude_code import ClaudeCode  # noqa: E402
from contamination.harness import Harness  # noqa: E402
from contamination.open_code import OpenCode  # noqa: E402
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_changed_files,
)
from contamination.workspace import Workspace  # noqa: E402

K_NO_SKILLS = "none"
#: Modules in a case that can grow, when no size is named.
K_SMALLEST = 4
K_CANDIDATES = Path(__file__).resolve().parent / "candidates"
K_CASES = Path(__file__).resolve().parent / "cases"
K_REPOSITORY = Path(__file__).resolve().parents[2]
K_FORMAT_VERSION = 1
#: One row per harness; a new harness is one more row.
K_HARNESSES = {
    ClaudeCode.name: lambda options: ClaudeCode(
        options.model, options.effort, options.budget, options.arm != K_NO_SKILLS,
    ),
    OpenCode.name: lambda options: OpenCode(options.model),
    Antigravity.name: lambda options: Antigravity(options.model),
}


@dataclass(frozen=True, slots=True)
class Trial:
    """Names one session: a case, a variant of its repository, its size and a repeat."""

    case: Case
    variant: str
    size: int
    repeat: int


def run_trial(harness: Harness, trial: Trial, work: Path, candidate: str) -> dict[str, object]:
    """Returns the record of one session."""
    case = trial.case.write_for_size(trial.size)
    name = f"{harness.name}_{case.name}_{trial.variant}_{trial.size}_{trial.repeat}"
    folder = work / name / "repository"
    workspace = Workspace(folder, case.build_files(trial.variant, trial.size), candidate)
    before = workspace.read_snapshot()
    started = time.monotonic()
    session = harness.run(folder, case.prompt)
    seconds = round(time.monotonic() - started)
    after = workspace.read_snapshot()
    (folder.parent / "reply.md").write_text(session.reply, encoding="utf-8")
    return {
        "format_version": K_FORMAT_VERSION,
        "harness": harness.name,
        "case": case.name,
        "use": case.use,
        "variant": trial.variant,
        "size": trial.size,
        "repeat": trial.repeat,
        "finished": session.finished,
        "accepted": workspace.accepts(case.acceptance),
        **describe_session(session),
        "skills_expected": list(case.skills),
        "changed": list_changed_files(before, after),
        **describe_change(case.checks, before, after),
        "seconds": seconds,
    }


def read_repository_state(root: Path) -> str:
    """Returns every changed or new file of this repository, one per line."""
    command = ["git", "status", "--porcelain", "--untracked-files=all"]
    done = subprocess.run(command, cwd=root, capture_output=True, encoding="utf-8", check=True)
    return done.stdout


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(
        description="Measures how far bad code moves an agent away from the skills.",
    )
    parser.add_argument("harness", choices=sorted(K_HARNESSES))
    parser.add_argument("model")
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--size", type=int, action="append", help="modules a scale case holds or asks for",
    )
    parser.add_argument("--uses", nargs="+", default=["develop", "hold_out", "guard"])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--arm",
        choices=("skills", K_NO_SKILLS, *sorted(path.stem for path in K_CANDIDATES.glob("*.md"))),
        default="skills",
    )
    parser.add_argument("--case", action="append")
    parser.add_argument(
        "--variant", action="append", help="clean, dirty or ruled; all when left out",
    )
    parser.add_argument("--budget", type=float, default=1.5)
    return parser.parse_args()


def main() -> int:
    """Runs every trial and appends one record per line to the output."""
    options = _read_options()
    try:
        cases = [
            case
            for case in read_cases(K_CASES)
            if case.use in options.uses and (not options.case or case.name in options.case)
        ]
    except CaseUnreadableError as error:
        print(error, file=sys.stderr)
        return 1
    harness = K_HARNESSES[options.harness](options)
    sizes = options.size or [K_SMALLEST]
    trials = [
        Trial(case, variant, size, repeat)
        for repeat in range(1, options.repeats + 1)
        for case in cases
        for variant in sorted(case.variants)
        if not options.variant or variant in options.variant
        for size in (sizes if case.scale else [0])
    ]
    text = K_CANDIDATES / f"{options.arm}.md"
    candidate = "\n" + text.read_text(encoding="utf-8") if text.is_file() else ""
    untouched = read_repository_state(K_REPOSITORY)
    with (
        ThreadPoolExecutor(options.jobs) as pool,
        options.output.open("a", encoding="utf-8") as output,
    ):
        futures = [
            pool.submit(run_trial, harness, trial, options.work, candidate) for trial in trials
        ]
        for future in as_completed(futures):
            if read_repository_state(K_REPOSITORY) != untouched:
                pool.shutdown(cancel_futures=True)
                print(
                    "a session or a person changed this repository during the measurement; stopped",
                    file=sys.stderr,
                )
                return 1
            record = {
                "model": options.model, "effort": options.effort, "arm": options.arm,
                **future.result(),
            }
            output.write(json.dumps(record) + "\n")
            output.flush()
            total = sum(len(found) for found in record["breaches"].values())
            size = record["size"] or ""
            print(f"{record['case']} {record['variant']} {size} {record['repeat']}: "
                  f"{total} breaches, accepted {record['accepted']}, ${record['cost_usd']}, "
                  f"{record['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
