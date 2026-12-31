# session_runner.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs paid sessions side by side and keeps each record from the moment it exists."""

from __future__ import annotations

import json
import logging
import threading
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import final

K_LOGGER = logging.getLogger("sushiskills.contamination.session_runner")
Record = dict[str, object]


@dataclass(frozen=True, slots=True)
class Job:
    """Names a piece of work that yields a record after each of its sessions."""

    name: str
    run: Callable[[], Iterator[Record]]


@final
class SessionRunner:
    """Appends the records of jobs to a file; one job's failure takes no other job's record.

    The run ends early when what the sessions read has changed since the runner was made: a record
    from then on would be about something else.
    """

    def __init__(
        self, output: Path, stamp: Record, describe: Callable[[Record], str], read_state: Callable[[], str],
    ) -> None:
        """Creates a runner that adds the stamp to each record and prints its description."""
        self._output = output
        self._stamp = stamp
        self._describe = describe
        self._read_state = read_state
        self._untouched = read_state()
        self._lock = threading.Lock()
        self._stopped = threading.Event()

    def run(self, jobs: Sequence[Job], threads: int) -> bool:
        """Runs every job and returns whether all of them left every record."""
        failed = 0
        with ThreadPoolExecutor(threads) as pool:
            names = {pool.submit(self._run_job, job): job.name for job in jobs}
            for future in as_completed(names):
                error = future.exception()
                if error:
                    failed += 1
                    K_LOGGER.error("%s left no record: %r", names[future], error)
        if self._stopped.is_set():
            K_LOGGER.error("what the sessions read was changed during the run; it was stopped there")
        return not failed and not self._stopped.is_set()

    def _run_job(self, job: Job) -> None:
        """Runs one job, and keeps its records until the run is stopped."""
        if self._stopped.is_set():
            return
        for record in job.run():
            if not self._keep({**self._stamp, **record}):
                return

    def _keep(self, record: Record) -> bool:
        """Writes one record, unless the run is stopped or has to be; returns whether it was written."""
        with self._lock:
            if self._stopped.is_set():
                return False
            if self._read_state() != self._untouched:
                self._stopped.set()
                return False
            with self._output.open("a", encoding="utf-8", newline="\n") as output:
                output.write(json.dumps(record) + "\n")
            print(self._describe(record), flush=True)
            return True
