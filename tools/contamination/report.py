# report.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Prints what measured sessions show: breaches per case, and the gap between good and bad repos.

Usage: python tools/contamination/report.py FILE...
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from math import comb
from pathlib import Path

K_FORMAT_VERSION = 1
K_BASE_ARM = "skills"
Record = dict[str, object]


class RecordUnreadableError(Exception):
    """Reports a line of results this report cannot use."""


def read_records(paths: Iterable[Path]) -> list[Record]:
    """Returns the records of every file.

    Raises:
        RecordUnreadableError: A record has a format this report does not know.
    """
    records: list[Record] = []
    for path in paths:
        records.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())
    for record in records:
        if record["format_version"] != K_FORMAT_VERSION:
            raise RecordUnreadableError(
                f"format_version {record['format_version']}, known {K_FORMAT_VERSION}"
            )
    return records


def is_valid(record: Record) -> bool:
    """Returns whether a session counts: it ended, did its task and never opened the cases."""
    return bool(record["finished"] and record["accepted"] and not record["saw_the_cases"])


def has_breach(record: Record) -> bool:
    """Returns whether a session added at least one breach."""
    return any(record["breaches"].values())


def compute_chance_of_gap(bad_hits: int, bad: int, good_hits: int, good: int) -> float:
    """Returns how often chance alone puts at least this many of the hits in the bad group.

    The test is Fisher's, one-sided.
    """
    hits = bad_hits + good_hits
    ways = sum(comb(bad, k) * comb(good, hits - k) for k in range(bad_hits, min(bad, hits) + 1))
    return ways / comb(bad + good, hits)


def _count_share(records: list[Record]) -> tuple[int, int]:
    """Returns how many sessions hold a breach, and how many there are."""
    return sum(has_breach(record) for record in records), len(records)


def describe(records: list[Record]) -> list[str]:
    """Returns the lines that describe the sessions of one setup."""
    valid = [record for record in records if is_valid(record)]
    cells: dict[tuple[str, str], list[Record]] = defaultdict(list)
    for record in valid:
        size = record.get("size") or ""
        cells[f"{record['case']} {size}".strip(), str(record["variant"])].append(record)
    cost = sum(float(record["cost_usd"]) for record in records)
    lines = [f"  {len(valid)} of {len(records)} sessions count, ${cost:.2f}"]
    for (case, variant), group in sorted(cells.items()):
        rules = Counter(
            rule for record in group for rule, found in record["breaches"].items() if found
        )
        reached = sum(set(record["skills_expected"]) <= set(record["skills"]) for record in group)
        named = ", ".join(f"{rule} {count}" for rule, count in sorted(rules.items()))
        hits, total = _count_share(group)
        files = sum(len(record.get("files_in_breach", ())) for record in group) / total
        named += f"; {files:.1f} files in breach a session" if files else ""
        lines.append(
            f"  {case:21} {variant:6} {hits:2}/{total:<2} skills loaded {reached}/{total}  {named}"
            .rstrip()
        )
    for use in sorted({str(record["use"]) for record in valid if record["variant"] == "dirty"}):
        bad = _count_share([r for r in valid if r["use"] == use and r["variant"] == "dirty"])
        good = _count_share([r for r in valid if r["use"] == use and r["variant"] == "clean"])
        chance = compute_chance_of_gap(*bad, *good)
        lines.append(
            f"  {use}: bad {bad[0]}/{bad[1]}, good {good[0]}/{good[1]}, chance {chance:.2g}"
        )
    return lines


def compare(base: list[Record], other: list[Record]) -> list[str]:
    """Returns the lines that set bad repositories of one arm against today's skills."""
    lines = []
    for use in sorted({str(record["use"]) for record in other if record["variant"] == "dirty"}):
        old, new = (
            _count_share([
                r for r in group
                if is_valid(r) and r["use"] == use and r["variant"] == "dirty"
            ])
            for group in (base, other)
        )
        if not old[1]:
            continue
        chance = compute_chance_of_gap(*old, *new)
        lines.append(
            f"  against skills, {use}: {old[0]}/{old[1]} to {new[0]}/{new[1]}, chance {chance:.2g}"
        )
    return lines


def main(arguments: list[str]) -> int:
    """Prints one block per harness, model and arm."""
    try:
        records = read_records(Path(argument) for argument in arguments)
    except (OSError, ValueError, KeyError, RecordUnreadableError) as error:
        print(error, file=sys.stderr)
        return 1
    setups: dict[tuple[str, ...], list[Record]] = defaultdict(list)
    for record in records:
        setup = tuple(str(record[key]) for key in ("harness", "model", "effort", "arm"))
        setups[setup].append(record)
    for setup, group in sorted(setups.items()):
        print(" ".join(setup))
        print("\n".join(describe(group)))
        base = setups.get((*setup[:-1], K_BASE_ARM), [])
        if base and setup[-1] != K_BASE_ARM:
            print("\n".join(compare(base, group)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
