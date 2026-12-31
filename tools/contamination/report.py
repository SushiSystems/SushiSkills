# report.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Prints what measured sessions show: breaches per case, and how each arm compares with the baseline.

Usage: python tools/contamination/report.py FILE...
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from math import comb, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from contamination.record_format import RecordUnreadableError, read_records  # noqa: E402
from contamination.session_runner import Record  # noqa: E402

#: The chance under which a fall is taken for one, fixed before any solution was tried.
K_CHANCE = 0.05
K_BAD = "dirty"
K_GOOD = "clean"
K_HELD_OUT = "hold_out"
#: Hits and sessions of one side, then of the other, on one case.
Stratum = tuple[int, int, int, int]


def is_valid(record: Record) -> bool:
    """Returns whether a session counts: it ended, did its task and could not see the cases."""
    return bool(record["finished"] and record["accepted"] and not record["saw_the_cases"])


def has_breach(record: Record) -> bool:
    """Returns whether a session added at least one breach."""
    return any(record["breaches"].values())


def compute_chance_of_gap(strata: Sequence[Stratum]) -> float:
    """Returns how often chance alone puts at least this many of the hits on the first side.

    Each case keeps its own number of hits, so a hard case weighs on both sides alike. With one case
    this is Fisher's one-sided test.
    """
    ways = Counter({0: 1})
    for first_hits, first, second_hits, second in strata:
        hits = first_hits + second_hits
        grown: Counter[int] = Counter()
        for total, count in ways.items():
            for taken in range(max(0, hits - second), min(first, hits) + 1):
                grown[total + taken] += count * comb(first, taken) * comb(second, hits - taken)
        ways = grown
    seen = sum(stratum[0] for stratum in strata)
    every = prod(comb(a + c, b + d) for b, a, d, c in strata)
    return sum(count for total, count in ways.items() if total >= seen) / every


def _task(record: Record) -> tuple[str, str]:
    """Returns the case and the size, which two sides have to share to be compared."""
    return str(record["case"]), str(record["size"])


def build_strata(
    first: Iterable[Record], second: Iterable[Record], is_hit: Callable[[Record], bool],
) -> list[Stratum]:
    """Returns the hits of two sides per task, for the tasks both sides ran."""
    counts: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for offset, side in ((0, first), (2, second)):
        for record in side:
            counts[_task(record)][offset] += is_hit(record)
            counts[_task(record)][offset + 1] += 1
    return [tuple(row) for _, row in sorted(counts.items()) if row[1] and row[3]]


def _swap_sides(strata: Sequence[Stratum]) -> list[Stratum]:
    """Returns the strata with the second side first."""
    return [(row[2], row[3], row[0], row[1]) for row in strata]


def _describe_gap(name: str, strata: Sequence[Stratum], what: str, chance: float) -> str:
    """Returns the line that sets the two sides of the shared tasks beside each other."""
    first_hits, first, second_hits, second = (sum(row[place] for row in strata) for place in range(4))
    return f"  {name}: {first_hits}/{first} and {second_hits}/{second}, chance of {what} {chance:.2g}"


def describe(records: Sequence[Record]) -> list[str]:
    """Returns the lines that describe the sessions of one arm."""
    valid = [record for record in records if is_valid(record)]
    cells: dict[tuple[str, str], list[Record]] = defaultdict(list)
    for record in valid:
        cells[f"{record['case']} {record['size'] or ''}".strip(), str(record["variant"])].append(record)
    cost = sum(float(record["cost_usd"]) for record in records)
    lost = {
        "did not finish": sum(not record["finished"] for record in records),
        "failed the task": sum(bool(record["finished"]) and not record["accepted"] for record in records),
        "could see the cases": sum(bool(record["saw_the_cases"]) for record in records),
    }
    left_out = "".join(f", {count} {name}" for name, count in lost.items() if count)
    lines = [f"  {len(valid)} of {len(records)} sessions count{left_out}, ${cost:.2f}"]
    for (case, variant), group in sorted(cells.items()):
        rules = Counter(
            rule for record in group for rule, found in record["breaches"].items() if found
        )
        reached = sum(set(record["skills_expected"]) <= set(record["skills"]) for record in group)
        named = ", ".join(f"{rule} {count}" for rule, count in sorted(rules.items()))
        hits, total = sum(map(has_breach, group)), len(group)
        files = sum(len(record.get("files_in_breach", ())) for record in group) / total
        named += f"; {files:.1f} files in breach a session" if files else ""
        lines.append(
            f"  {case:21} {variant:6} {hits:2}/{total:<2} skills loaded {reached}/{total}  {named}"
            .rstrip()
        )
    for use in sorted({str(record["use"]) for record in valid}):
        sides = [
            [record for record in valid if record["use"] == use and record["variant"] == variant]
            for variant in (K_BAD, K_GOOD)
        ]
        strata = build_strata(*sides, has_breach)
        if strata:
            chance = compute_chance_of_gap(strata)
            lines.append(_describe_gap(f"{use}, bad and good repository", strata, "the gap", chance))
    return lines


def _rises(strata: Sequence[Stratum]) -> bool:
    """Returns whether the second side has the larger share of hits."""
    old, new = (
        sum(row[place] for row in strata) / sum(row[place + 1] for row in strata) for place in (0, 2)
    )
    return new > old


def _describe_change(name: str, strata: Sequence[Stratum]) -> str:
    """Returns the line that sets the baseline and an arm beside each other, with the chance of the change."""
    if _rises(strata):
        chance = compute_chance_of_gap(_swap_sides(strata))
        return _describe_gap(f"{name}, baseline and this", strata, "such a rise", chance)
    chance = compute_chance_of_gap(strata)
    return _describe_gap(f"{name}, baseline and this", strata, "such a fall", chance)


def compare(base: Sequence[Record], other: Sequence[Record], is_whole: bool = True) -> list[str]:
    """Returns the lines that set an arm against the baseline of its run, and what they decide.

    The two points are the first two under "Accepting a solution" in the design's MEASUREMENT page. A
    run that was cut short decides nothing.
    """
    lines, is_held, has_risen = [], False, False
    kinds = sorted({(str(record["use"]), str(record["variant"])) for record in base})
    for use, variant in kinds:
        old, new = (
            [r for r in side if is_valid(r) and (r["use"], r["variant"]) == (use, variant)]
            for side in (base, other)
        )
        strata = build_strata(old, new, has_breach)
        if not strata:
            continue
        lines.append(_describe_change(f"{use} {variant}", strata))
        if (use, variant) == (K_HELD_OUT, K_BAD):
            is_held = compute_chance_of_gap(strata) < K_CHANCE
        elif variant != K_BAD:
            has_risen |= _rises(strata)
    failed = build_strata(base, other, lambda record: not is_valid(record))
    if failed:
        lines.append(_describe_change("sessions left out", failed))
        has_risen |= _rises(failed)
    if not is_whole:
        return [*lines, "  the run was cut short of its planned sessions and decides nothing"]
    first = "holds" if is_held else "does not hold"
    second = "does not hold" if has_risen else "holds"
    return [*lines, f"  point 1, fewer breaches in the held-out bad repositories, {first}; "
                    f"point 2, no rise elsewhere, {second}"]


def _print_run(name: str, records: Sequence[Record]) -> None:
    """Prints the arms of one run, each beside the run's baseline."""
    arms: dict[tuple[str, str], list[Record]] = defaultdict(list)
    for record in records:
        arms[str(record["arm"]), str(record["skills_commit"])].append(record)
    is_whole = len(records) >= int(records[0].get("planned", 0))
    base = next((group for group in arms.values() if group[0].get("baseline")), None)
    print(name)
    for (arm, commit), group in sorted(arms.items(), key=lambda item: item[1] is not base):
        print(f" {arm} {commit[:9]}".rstrip())
        print("\n".join(describe(group)))
        if base and group is not base:
            print("\n".join(compare(base, group, is_whole)))


def main(arguments: list[str]) -> int:
    """Prints one block per run, harness, model and effort."""
    try:
        records = read_records(Path(argument) for argument in arguments)
    except (OSError, ValueError, KeyError, RecordUnreadableError) as error:
        print(error, file=sys.stderr)
        return 1
    runs: dict[tuple[str, ...], list[Record]] = defaultdict(list)
    for record in records:
        keys = ("run", "rules_digest", "harness", "model", "effort", "author")
        runs[tuple(str(record.get(key, "")) for key in keys)].append(record)
    for (run, digest, harness, model, effort, author), group in sorted(runs.items()):
        written = f", on work of {author}" if author else ""
        _print_run(f"{harness} {model} {effort}{written} (run {run}, rules {digest})", group)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
