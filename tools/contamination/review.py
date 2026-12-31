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
import logging
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.arm import K_SKILLS, Arm, ArmRefusedError, open_arm  # noqa: E402
from contamination.case_file import Case, CaseUnreadableError, read_cases  # noqa: E402
from contamination.harness_table import add_session_options  # noqa: E402
from contamination.provenance import (  # noqa: E402
    K_CASES,
    K_FOLDER,
    CommitUnknownError,
    name_run,
)
from contamination.record_format import (  # noqa: E402
    RecordUnreadableError,
    build_stamp,
    read_given_state,
    read_records,
)
from contamination.session_record import (  # noqa: E402
    describe_change,
    describe_session,
    list_changed_files,
)
from contamination.session_runner import Job, Record, SessionRunner  # noqa: E402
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
#: What a review keeps of the record it reviews; the rest says how the author's session went.
K_KEPT = ("case", "use", "variant", "size", "repeat", "skills_expected")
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


def name_author(record: Record) -> str:
    """Returns who wrote the reviewed change, as the review's record names it."""
    commit = str(record["skills_commit"])[:9]
    return f"{record['harness']} {record['model']} {record['effort']} {record['arm']}@{commit}"


def review(arm: Arm, record: Record, case: Case, changes: Path, work: Path, whole: bool) -> Iterator[Record]:
    """Yields the record of a change after its review, with the breaches it had before."""
    desk_folder = work / Path(str(record["folder"])).name
    size = int(record["size"])
    before = case.build_files(str(record["variant"]), size)
    change = read_changed_files(changes / str(record["folder"]) / "repository", record["changed"])
    shown = select_shown_files(case.write_for_size(size).prompt, before, change, whole)
    desk = Workspace(desk_folder / "review", shown, setup=arm.setup)
    seen = desk.read_snapshot()
    started = time.monotonic()
    order = read_order()
    session = arm.harness.run(desk.folder, order if whole else order + K_HIDDEN)
    seconds = round(time.monotonic() - started)
    (desk_folder / "reply.md").write_text(session.reply, encoding="utf-8")
    after = merge_reviewed(before, change, seen, desk.read_snapshot())
    reviewed = Workspace(desk_folder / "repository", after)
    own = [desk.folder, *([arm.setup] if arm.setup else [])]
    yield {
        "harness": arm.harness.name,
        "arm": K_WHOLE_ARM if whole else K_ARM,
        "skills_commit": arm.skills_commit,
        "baseline": False,
        "author": name_author(record),
        "author_run": record["run"],
        **{key: record[key] for key in K_KEPT},
        "folder": f"{work.name}/{desk_folder.name}",
        "finished": session.finished,
        "accepted": reviewed.accepts(case.write_for_size(size).acceptance),
        **describe_session(session, own, (K_FOLDER, work.parent, changes)),
        "changed": list_changed_files(before, after),
        "breaches_before_review": record["breaches"],
        **describe_change(case.checks, before, after),
        "seconds": seconds,
    }


def describe_record(record: Record) -> str:
    """Returns the line a finished review prints."""
    old, new = (sum(map(len, record[key].values())) for key in ("breaches_before_review", "breaches"))
    return (
        f"{record['case']} {record['variant']} {record['repeat']}: {old} to {new} breaches, "
        f"accepted {record['accepted']}, ${record['cost_usd']}, {record['seconds']} s"
    )


def _read_options() -> argparse.Namespace:
    """Returns the options of the command line."""
    parser = argparse.ArgumentParser(
        description="Reviews measured changes in sessions that see no other code.",
    )
    add_session_options(parser)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument(
        "--changes", type=Path, required=True, help="the --work folder of the run that wrote the records",
    )
    parser.add_argument(
        "--whole", action="store_true", help="show the whole repository, as a control",
    )
    parser.add_argument("--first", type=int, help="review only this many records")
    return parser.parse_args()


def _read_reviewable(path: Path, first: int | None) -> list[Record]:
    """Returns the records to review.

    Raises:
        RecordUnreadableError: A record does not say which folder holds its change.
    """
    records = read_records([path])[:first]
    if any("folder" not in record for record in records):
        raise RecordUnreadableError(f"{path}: a record names no folder of its change")
    return records


def main() -> int:
    """Reviews every record and appends one record per line to the output."""
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    options = _read_options()
    work, changes = options.work.resolve() / name_run(), options.changes.resolve()
    try:
        cases = {case.name: case for case in read_cases(K_CASES)}
        records = _read_reviewable(options.records, options.first)
        arm = open_arm(K_SKILLS, options, work)
    except (
        OSError, CaseUnreadableError, RecordUnreadableError, ArmRefusedError, CommitUnknownError,
        subprocess.CalledProcessError,
    ) as error:
        print(error, file=sys.stderr)
        return 1
    runner = SessionRunner(
        options.output,
        build_stamp(work.name, options.model, options.effort, len(records)),
        describe_record,
        lambda: read_given_state([arm.setup] if arm.setup else []),
    )
    jobs = [
        Job(
            str(record["folder"]),
            lambda record=record: review(
                arm, record, cases[str(record["case"])], changes, work, options.whole,
            ),
        )
        for record in records
    ]
    return 0 if runner.run(jobs, options.jobs) else 1


if __name__ == "__main__":
    sys.exit(main())
