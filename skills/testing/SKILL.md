---
name: testing
description: Use when fixing a bug, adding behaviour, writing or changing a test, updating a golden file, seeing a test fail intermittently, deciding whether a change is tested enough, making code testable, or when a test run is slow or the number of tests has grown, in a repository.
---

# Testing

A test checks one promise of a public interface against a named oracle, at the smallest size that
sees it, and fails when the promise breaks. `REVIEWING.md` gives verdicts.

## A test

- One promise, one when; the name is the promise as a sentence that names the unit, written as the
  language writes names: `GemmWithBetaZeroIgnoresNanInC`.
- The expected value never comes from running the code under test.
- It kills a mutant or reproduces its commit's defect; a refactor never breaks it.
- Public interface only; a private function that needs a test belongs in its own module.
- Straight-line body: no `if`, loop or `try` outside a row table.
- Never weakened, skipped or deleted so that a run passes. A test that contradicts the
  specification is reported, and that is a finished result.

Forbidden kinds, with examples: `references/test-shape.md`.

## Sizes

The promise decides the size, never the code around it. Take these steps for each promise:

1. Say it in one sentence. If the sentence names no file, device, thread, process, socket or clock,
   the test is `small`. "A password under 8 characters is refused" is `small`, also when the code
   that refuses it is a server's request handler.
2. Write it with values only. When that is impossible, the decision is buried: move it into a unit
   that takes values, then write the `small` test. A `medium` test is never the way round this step.
3. Only then, one `medium` test for each boundary the code crosses: bytes reach the file, the kernel
   matches the host. It repeats no case a `small` test holds.
4. A unit with a `medium` or `large` test and no `small` one is unfinished.

Every test writes its size. `small`: own memory, one thread, injected clock and seed; timeout 1 s.
`medium`: one machine; 10 s. `large`: whole scenes or real hardware; 120 s; the owner runs it before
a release. A timeout ends a hung test case; it is not a speed limit. `references/sizes.md`.

## Budgets

A budget is the speed a passing test is held to, well under its timeout. Where the repository's
test command measures time, it fails a test over its budget; elsewhere the reviewer does.

| Budget | Value |
| --- | --- |
| A `small` test | 100 ms |
| A `medium` test after the shared fixture | 5 s |
| A `large` test | 30 s |
| A repository's pre-merge run (`small` and `medium`), wall | 600 s |

## Oracles, seams, running

Oracles, tolerances and seams: `references/oracles.md`, `references/architecture.md`. Running,
shuffling and proof of value: `references/running.md`. Flaky tests, quarantine and golden files:
`references/determinism.md`. A golden file changes only with the owner's approval; when one fails,
report the difference and stop.

## The agent

List the promises first; take the smallest size; name the oracle; report each test
added, and for each `medium` or `large` one its boundary and the `small` tests of the same unit.
The one who builds the finished work runs the module's tests, once, through the project's test
command. The owner starts `large` tests; name the filter that selects the module's. A bug fix writes the regression test, named for the defect, before the fix; it
runs once, in the single run after the single build.
`references/workflow.md`, `references/programs.md`.
