---
name: performance
description: Use when optimising code, claiming a change is faster or lighter, writing a benchmark, choosing a data layout for a hot path, or reviewing a perf commit, in a repository.
---

# Performance

Performance comes second to maintainability and is never guessed. A hot path's structure is
set at design time; every change beyond that is measured.

## At design time, without measuring

For any per-frame, per-element or per-sample path:

- Contiguous storage and handles, not pointer graphs.
- No allocation, locking, logging or virtual dispatch per element.
- Work batched by kind; data laid out for the loop that reads it.
- Data stays on the device that computes it; no read-back to hand it to another device.
- Containers reserved when their size is known.

## Measured, always

An optimisation is a claim and needs evidence, taken as `references/measurement.md` says: sample
count, spread, correctness check and when a difference counts.

1. Measure first.
2. Change one thing.
3. Measure again the same way.
4. The commit is `perf(scope): ...`, its body giving both numbers and the interval on their ratio:
   `step: 4.12 ms → 2.87 ms, ratio 0.70 (95% interval 0.69 to 0.71, 5 runs a side, release build, 10 000 bodies)`.

An optimisation whose gain is noise is reverted, not kept "because it cannot hurt". One
that costs readability must buy a gain worth the cost.

## Benchmarks

Two shapes; test sizes are for tests, a benchmark carries none. Every benchmark runs through the
project CLI, never the build system; prints numbers and never passes or fails a test run; states
its input size and build type.

- **Micro:** one unit's time or memory; beside the unit's tests as `benchmark_<name>.cpp`, labelled
  `benchmark`; run by the CLI's `bench`. It gates a change only on a dedicated machine, against that
  machine's baseline and noise, never on a shared runner.
- **Scenario:** a whole subsystem run with its own `main()`, in `applications/benchmarks/<name>/`,
  listed in its `README.md`; run by the CLI's `bench <name> -- <options>`. One per subsystem (a variant
  is an option); a meaningful default with no option; every number-changing input is an option;
  reports its samples (`references/measurement.md`), machine and build, as `<name> <value> <unit>` lines or
  one CSV (`file-formats`); never gates a pull request or release, its numbers go in the release
  report.

A program measuring what a subsystem does, not how fast, is a probe (`testing`); a probe and a
scenario benchmark may share a name.

Recorded results go in `docs/reference/BENCHMARKS.md`, published as `references/recorded-results.md`
says, and the root README shows their headline rows (`documentation`, `references/root-readme.md`).

Excuses and folder placement: `references/benchmarks.md`.
