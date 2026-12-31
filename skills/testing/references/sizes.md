# Testing: sizes

Read this when choosing a size, writing it in a test, or reading the share of sizes a run prints.
The rules are in `../SKILL.md`.

## Sizes

A size is what a test may touch. Time follows from it; it does not define it.

| Size | May touch | Never | Timeout | Runs |
| --- | --- | --- | --- | --- |
| `small` | the memory of its own process, one thread, an injected clock and seed | a device, a file, a socket, a thread, a sleep, the environment, the real clock, a process-wide instance | 1 s | pre-merge |
| `medium` | one machine: the device the test program made once, a per-test temporary folder, localhost, threads, a software device | making a device, queue or runtime, a sleep, the network beyond localhost, state remaining after the test ends | 10 s | pre-merge |
| `large` | anything, including whole scenes, scale and speed on real hardware | — | 120 s | the owner's machine before a release, on no CI runner |

A process-wide instance has one exception in a `small` test: a scoped in-memory sink the test installs on
the process-wide logger and that puts the old sink back on exit. The tests of one program run one at a
time, so no other test sees it. A death test is `medium`, since it starts a child process, and so is a
test that replaces a process-wide hook such as the global allocator, scoped by a guard.

The timeouts detect hangs. Each holds for one test case, never for a run; a batch of cases in one
process has its size's timeout times their number. "Budgets" in `../SKILL.md` holds the speed a test is
held to.

**A medium test checks a boundary:** that a kernel matches its host reference, that an adapter writes
the bytes its port promises, that two threads hand a value over. The device is software in CI and real on the owner's machine;
the test and its size stay the same. Logic behind the boundary is tested
`small`. A medium test that would pass with the device replaced by its host implementation is a small
test in the wrong place.

**Small first.** The steps in `../SKILL.md` give the size. When only a `medium` test can check a promise that
is logic, the code lacks a seam: add it first (`architecture.md`, "Architecture for small tests"), then write
the `small` test. The seam is part of the task. It needs the owner only when it changes the public surface.

The same function read twice:

| Promise | Names | Test |
| --- | --- | --- |
| A password under 8 characters is refused | nothing outside | `small`, on `is_strong(password)` |
| A password without a digit is refused | nothing outside | `small`, on the same function |
| A refused password is answered with status 422 | a socket | `medium`, one, on localhost |

Three `medium` tests that each start the server to check a password are the mistake this step prevents: they are slow,
they fail for reasons that are no password, and the password rule has no test of its own.

**Small before larger, per unit.** The logic a `medium` or `large` test passes through has its
`small` tests first. A unit with a `medium` or `large` test and no `small` test of its logic lacks a
seam; the larger test then checks only its boundary or its scale, never a promise the `small` tests
already keep.

**Suite shape.** The test command prints the share of each size per module. The share is a reading,
never a target: no task, plan or acceptance criterion names a percentage. A module whose tests are
mostly `medium` holds logic that only a device, a file or a thread can reach, so every promise there
is checked on the slowest, flakiest path; the reading shows where a seam is missing. It is never
fixed by adding, splitting or relabelling tests. Work is accepted on what it proves: the logic it
touched runs in tests that reach no file, process, clock or device, each test file keeps the
boundary in one `medium` class, and, where the owner asked for a mutation run, the mutants on its
changed lines are killed.

### Where the size is written

In the test itself, in the way the language's runner reads it: a prefix of the suite's or the test's name,
a mark or a category. The `Testing` slot of the language's pack gives the form.

Where a repository wires sizes into its build or test runner, the size is read from there and sets the
label and the timeout; elsewhere the reviewer reads it. Wired, no build file lists suites by size, and a
suite with no size fails the build or the collection.

The rule reaches every test in the repository: `tests/`, `cli/tests/`, `tools/tests/`, a package's
`__tests__/`, a sub-tree such as `gui/tests/`.

`quarantined` is the one label a build file lists by name, because it is a state with a backlog
entry, not a property of the test. A `Benchmark_` suite is a benchmark and carries no size.

Every test writes its size, and a check enforces it where one exists.
