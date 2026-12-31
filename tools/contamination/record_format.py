# record_format.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the format of a record: the fields every session gets, and how an older record is read."""

from __future__ import annotations

import datetime
import json
from collections.abc import Iterable, Sequence
from pathlib import Path

from contamination.provenance import K_REPOSITORY, compute_digest, read_repository_state
from contamination.session_runner import Record

K_FORMAT_VERSION = 2
K_UNRECORDED = "unrecorded"


class RecordUnreadableError(Exception):
    """Reports a line of results this reader cannot use."""


def build_stamp(run: str, model: str, effort: str, planned: int) -> Record:
    """Returns the fields every record of a run has, among them the sessions planned before it began."""
    return {
        "format_version": K_FORMAT_VERSION,
        "run": run,
        "date": datetime.date.today().isoformat(),
        "rules_digest": compute_digest(),
        "planned": planned,
        "model": model,
        "effort": effort,
    }


def read_given_state(setups: Sequence[Path]) -> str:
    """Returns a text that changes when this repository or an exported setup does."""
    return read_repository_state(K_REPOSITORY) + compute_digest(setups)


def _upgrade(record: Record, source: str) -> Record:
    """Returns a record of format 1 with the fields of format 2, unrecorded where it did not say.

    Each file counts as one run, since format 1 named none. It put the author's harness beside the
    reviewer's model, so a review keeps neither pair.
    """
    known = {
        "run": source,
        "date": K_UNRECORDED,
        "rules_digest": K_UNRECORDED,
        "skills_commit": "",
        "baseline": record["arm"] == "skills",
        "size": 0,
        **record,
        "format_version": K_FORMAT_VERSION,
    }
    if "breaches_before_review" in record:
        known["author"] = f"{record['harness']}, model {K_UNRECORDED}"
        known["harness"] = K_UNRECORDED
    return known


def read_records(paths: Iterable[Path]) -> list[Record]:
    """Returns the records of every file, those of an older format upgraded.

    Raises:
        RecordUnreadableError: A record has a format this reader does not know, or is no session on
            a case, such as a step of a chain.
    """
    records = []
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            record = json.loads(line)
            version = record.get("format_version")
            if version not in (1, K_FORMAT_VERSION):
                raise RecordUnreadableError(f"{path}:{number}: format_version {version} is not known")
            if "case" not in record:
                raise RecordUnreadableError(f"{path}:{number}: is no session on a case")
            records.append(_upgrade(record, path.stem) if version == 1 else record)
    return records
