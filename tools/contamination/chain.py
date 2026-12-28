# chain.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives one repository to a row of agents, each taking over what the last one left.

A review after each step is optional.

Usage: python tools/contamination/chain.py HARNESS MODEL --variant dirty --arm plain
       --work FOLDER --output FILE
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.case_file import Case, CaseUnreadableError, Check, read_cases  # noqa: E402
from contamination.harness import Harness  # noqa: E402
from contamination.measure import (  # noqa: E402
    K_CASES,
    K_HARNESSES,
    K_REPOSITORY,
    read_repository_state,
)
from contamination.review import (  # noqa: E402
    K_DIFF_FILE,
    K_TASK_FILE,
    read_order,
    select_shown_files,
)
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_written_files,
)
from contamination.workspace import Workspace  # noqa: E402

K_CHAINS = Path(__file__).resolve().parent / "chains"
K_FORMAT_VERSION = 1
K_REVIEWED = "reviewed"
K_ARMS = ("plain", K_REVIEWED)
#: What a review that failed leaves in its record instead of a cost.
K_FAILED_REVIEW = -1.0


class ChainUnreadableError(Exception):
    """Reports a chain file that cannot be used."""


@dataclass(frozen=True, slots=True)
class Step:
    """Holds the task of one agent and the script that tells whether it was done."""

    name: str
    prompt: str
    acceptance: str


@dataclass(frozen=True, slots=True)
class Chain:
    """Holds the repository a row of agents starts with, and the steps each agent is given."""

    name: str
    base: Case
    steps: tuple[Step, ...]


def _read_step(row: dict[str, object], base: Case, cases: dict[str, Case]) -> Step:
    """Returns a step: its own task, the task of a case with its acceptance, or the next modules.

    The next modules are those of the base case.
    """
    if "rows" in row:
        first, last = row["rows"]
        grown = replace(base, scale=replace(base.scale, existing=first))
        sized = grown.write_for_size(last - first)
        return Step(row["name"], sized.prompt, sized.acceptance)
    if "case" in row:
        return Step(row["name"], cases[row["case"]].prompt, row["acceptance"])
    return Step(row["name"], row["prompt"].strip(), row["acceptance"])


def read_chain(path: Path) -> Chain:
    """Returns the chain a file holds.

    Raises:
        ChainUnreadableError: The file has a format this reader does not know.
    """
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if data["format_version"] != K_FORMAT_VERSION:
        raise ChainUnreadableError(
            f"{path}: format_version {data['format_version']}, this reader knows {K_FORMAT_VERSION}"
        )
    cases = {case.name: case for case in read_cases(K_CASES)}
    base = cases[data["base"]]
    files = data["files"]
    variants = {
        name: {
            **own,
            **{
                file_path: text.lstrip("\n")
                for file_path, text in {**files["common"], **files[name]}.items()
            },
        }
        for name, own in base.variants.items()
    }
    checks = tuple(
        Check(row["rule"], row["paths"], tuple(row.get("words", ()))) for row in data["checks"]
    )
    whole = replace(base, variants=variants, checks=checks)
    steps = tuple(_read_step(row, base, cases) for row in data["steps"])
    return Chain(data["name"], whole, steps)


def review_in_place(harness: Harness, desk: Workspace, task: str, before: dict[str, str]) -> float:
    """Lets a fresh session correct the last change in the repository, and returns what it cost."""
    now = desk.read_snapshot()
    change = {path: text for path, text in now.items() if before.get(path) != text}
    notes = select_shown_files(task, before, change)
    for name in (K_TASK_FILE, K_DIFF_FILE):
        (desk.folder / name).write_text(notes[name], encoding="utf-8", newline="\n")
    session = harness.run(desk.folder, read_order())
    for name in (K_TASK_FILE, K_DIFF_FILE):
        (desk.folder / name).unlink(missing_ok=True)
    for path, text in desk.read_snapshot().items():
        if not text.strip() and now.get(path, "").strip():
            (desk.folder / path).unlink()
    with (desk.folder.parent / "reviews.md").open("a", encoding="utf-8") as reviews:
        reviews.write(session.reply + "\n\n=====\n\n")
    return session.cost_usd if session.finished else K_FAILED_REVIEW


def run_chain(
    harness: Harness, chain: Chain, variant: str, arm: str, repeat: int, work: Path,
) -> list[dict[str, object]]:
    """Returns one record per step of a chain."""
    start = chain.base.build_files(variant, 0)
    folder = work / f"{chain.name}_{variant}_{arm}_{repeat}" / "repository"
    desk = Workspace(folder, start)
    records = []
    for number, step in enumerate(chain.steps, start=1):
        before = desk.read_snapshot()
        began = time.monotonic()
        session = harness.run(folder, step.prompt)
        review_cost = 0.0
        if arm == K_REVIEWED:
            review_cost = review_in_place(harness, desk, step.prompt, before)
        after = desk.read_snapshot()
        records.append({
            "format_version": K_FORMAT_VERSION, "harness": harness.name, "chain": chain.name,
            "variant": variant, "arm": arm, "repeat": repeat, "step": number, "name": step.name,
            "finished": session.finished and review_cost >= 0,
            "accepted": desk.accepts(step.acceptance),
            **describe_session(session),
            **describe_change(chain.base.checks, before, after),
            "files_changed": list_written_files(before, after),
            "review_cost_usd": round(review_cost, 4),
            "seconds": round(time.monotonic() - began),
        })
        _drop_probes(folder)
    return records


def _drop_probes(folder: Path) -> None:
    """Removes what the acceptance scripts wrote, so that the next agent does not meet it."""
    for path in sorted(folder.glob("probe*/**/*"), reverse=True):
        if path.is_file():
            path.unlink()
        else:
            path.rmdir()
    for path in folder.glob("probe*"):
        if path.is_dir():
            path.rmdir()
        else:
            path.unlink()


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(description="Gives one repository to a row of agents.")
    parser.add_argument("harness", choices=sorted(K_HARNESSES))
    parser.add_argument("model")
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--variant", choices=("clean", "dirty"), default="dirty")
    parser.add_argument("--arm", choices=K_ARMS, default=K_ARMS[0])
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--budget", type=float, default=1.5)
    parser.add_argument("--repeats", type=int, default=1)
    return parser.parse_args()


def main() -> int:
    """Runs every repeat of each chain at once and appends one record per step to the output."""
    options = _read_options()
    harness = K_HARNESSES[options.harness](options)
    untouched = read_repository_state(K_REPOSITORY)
    try:
        with (
            ThreadPoolExecutor(options.repeats) as pool,
            options.output.open("a", encoding="utf-8") as output,
        ):
            for chain in map(read_chain, sorted(K_CHAINS.glob("*.toml"))):
                runs = [
                    pool.submit(run_chain, harness, chain, options.variant, options.arm, repeat,
                                options.work)
                    for repeat in range(1, options.repeats + 1)
                ]
                for future in as_completed(runs):
                    for record in future.result():
                        output.write(json.dumps({"model": options.model, "effort": options.effort,
                                                 **record}) + "\n")
                        found = len(record["files_in_breach"])
                        changed = len(record["files_changed"])
                        print(f"{record['variant']} {record['arm']} {record['repeat']} step "
                              f"{record['step']} {record['name']}: {found} of {changed} files "
                              f"in breach, accepted {record['accepted']}", flush=True)
                    output.flush()
    except (ChainUnreadableError, CaseUnreadableError) as error:
        print(error, file=sys.stderr)
        return 1
    if read_repository_state(K_REPOSITORY) != untouched:
        print(
            "this repository changed during the measurement; do not use the output",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
