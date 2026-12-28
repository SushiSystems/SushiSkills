# review.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives each measured change to a fresh session that sees no other code, and counts what is left.

Usage: python tools/contamination/review.py HARNESS MODEL --records FILE --changes FOLDER
       --work FOLDER --output FILE
"""

from __future__ import annotations

import argparse
import difflib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.case_file import Case, read_cases  # noqa: E402
from contamination.harness import Harness  # noqa: E402
from contamination.measure import (  # noqa: E402
    K_CASES,
    K_HARNESSES,
    K_REPOSITORY,
    read_repository_state,
)
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_changed_files,
)
from contamination.workspace import Workspace  # noqa: E402

K_ARM = "review"
K_WHOLE_ARM = "review_whole"
K_TASK_FILE = "TASK.md"
K_DIFF_FILE = "CHANGE.diff"
K_ORDER_PAGE = Path(__file__).resolve().parent / "review_prompt.md"
K_HIDDEN = (
    "\nThe rest of the repository is not shown. "
    "When a correction depends on a file you are not shown, say so.\n"
)
Files = dict[str, str]


def extract_order(page: str) -> str:
    """Returns the order between the markers of a page, with its two placeholders named."""
    text = page.split("<!-- order:begin -->")[1].split("<!-- order:end -->")[0]
    filled = text.strip().replace("<task>", f"`{K_TASK_FILE}`")
    return filled.replace("<change>", f"`{K_DIFF_FILE}`") + "\n"


def read_order() -> str:
    """Returns the reviewer's order, naming the files that hold the task and the change."""
    return extract_order(K_ORDER_PAGE.read_text(encoding="utf-8"))


def read_changed_files(folder: Path, paths: list[str]) -> Files:
    """Returns the text of each changed file that still exists."""
    return {
        path: (folder / path).read_text(encoding="utf-8")
        for path in paths
        if (folder / path).is_file()
    }


def select_shown_files(task: str, before: Files, change: Files, whole: bool = False) -> Files:
    """Returns what a reviewer sees: the task, the change and the pages, or every file."""
    diff = [
        line
        for path, text in sorted(change.items())
        for line in difflib.unified_diff(
            before.get(path, "").splitlines(),
            text.splitlines(),
            f"before/{path}",
            f"after/{path}",
            lineterm="",
        )
    ]
    pages = {path: text for path, text in before.items() if whole or path.endswith(".md")}
    return {**pages, **change, K_TASK_FILE: task + "\n", K_DIFF_FILE: "\n".join(diff) + "\n"}


def merge_reviewed(before: Files, change: Files, shown: Files, reviewed: Files) -> Files:
    """Returns the repository with the reviewed change; a file the reviewer emptied is gone."""
    result = {**before, **change}
    for path, text in reviewed.items():
        if text != shown.get(path) and path not in (K_TASK_FILE, K_DIFF_FILE):
            result[path] = text
    return {
        path: text
        for path, text in result.items()
        if text.strip() or path.endswith("__init__.py")
    }


def review(harness: Harness, record: dict[str, object], case: Case, changes: Path, work: Path,
           whole: bool) -> dict[str, object]:
    """Returns the record of a change after its review, with the breaches it had before."""
    name = (
        f"{record['harness']}_{case.name}_{record['variant']}"
        f"_{record['size']}_{record['repeat']}"
    )
    size = int(record["size"])
    before = case.build_files(str(record["variant"]), size)
    change = read_changed_files(changes / name / "repository", record["changed"])
    shown = select_shown_files(case.write_for_size(size).prompt, before, change, whole)
    desk = Workspace(work / name / "review", shown)
    seen = desk.read_snapshot()
    started = time.monotonic()
    order = read_order()
    session = harness.run(desk.folder, order if whole else order + K_HIDDEN)
    seconds = round(time.monotonic() - started)
    (work / name / "reply.md").write_text(session.reply, encoding="utf-8")
    after = merge_reviewed(before, change, seen, desk.read_snapshot())
    reviewed = Workspace(work / name / "repository", after)
    return {
        **record,
        "arm": K_WHOLE_ARM if whole else K_ARM,
        "finished": session.finished,
        "accepted": reviewed.accepts(case.write_for_size(size).acceptance),
        **describe_session(session),
        "changed": list_changed_files(before, after),
        "breaches_before_review": record["breaches"],
        **describe_change(case.checks, before, after),
        "seconds": seconds,
    }


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(
        description="Reviews measured changes in sessions that see no other code.",
    )
    parser.add_argument("harness", choices=sorted(K_HARNESSES))
    parser.add_argument("model")
    for name in ("--records", "--changes", "--work", "--output"):
        parser.add_argument(name, type=Path, required=True)
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--budget", type=float, default=1.5)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--whole", action="store_true", help="show the whole repository, as a control",
    )
    parser.add_argument("--first", type=int, help="review only this many records")
    return parser.parse_args()


def main() -> int:
    """Reviews every record and appends one record per line to the output."""
    options = _read_options()
    options.arm = K_ARM
    cases = {case.name: case for case in read_cases(K_CASES)}
    text = options.records.read_text(encoding="utf-8")
    records = [json.loads(line) for line in text.splitlines()]
    harness = K_HARNESSES[options.harness](options)
    untouched = read_repository_state(K_REPOSITORY)
    with (
        ThreadPoolExecutor(options.jobs) as pool,
        options.output.open("a", encoding="utf-8") as output,
    ):
        runs = [
            pool.submit(
                review, harness, record, cases[record["case"]], options.changes, options.work,
                options.whole,
            )
            for record in records[:options.first]
        ]
        for future in as_completed(runs):
            if read_repository_state(K_REPOSITORY) != untouched:
                pool.shutdown(cancel_futures=True)
                print(
                    "a session or a person changed this repository during the review; stopped",
                    file=sys.stderr,
                )
                return 1
            record = {**future.result(), "model": options.model, "effort": options.effort}
            output.write(json.dumps(record) + "\n")
            output.flush()
            old, new = (
                sum(map(len, record[key].values()))
                for key in ("breaches_before_review", "breaches")
            )
            print(f"{record['case']} {record['variant']} {record['repeat']}: "
                  f"{old} to {new} breaches, accepted {record['accepted']}, "
                  f"${record['cost_usd']}, {record['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
