# Backlog

Open work and defects. `python -m tools backlog` reads and writes this file; no row is edited by
hand. An unanswered question is not work; it stays in its design topic.

- `ID`: `B-<n>`, taken from the "Next ID" line, which then goes up by one. Never reused.
- `Pri`: `P0` data lost or check broken, `P1` blocks other work, `P2` has a workaround, `P3`
  improvement. An entry older than 2, 14, 90 or 180 days for its priority is late; `backlog
  check` reports it and does not fail. `backlog add` asks the owner on their screen before it
  opens a `P2` or `P3` entry.
- `State`: `open`, `blocked` (`Blocked by` names the blocker), `unmeasured` (built, waiting for a
  run or a measurement) or `decision` (waits on the owner).
- `Source`: the path the entry is about; `backlog here <path>` lists the entries on a path.
- `Origin`: empty for the repository's own defect, or `toolchain`, `dependency` or
  `<repository> B-<n>`.
- `backlog close <ID>` deletes the row in the commit that finishes it and prints the changelog
  line to write.

Next ID: B-1

| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
