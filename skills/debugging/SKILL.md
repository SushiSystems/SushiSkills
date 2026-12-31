---
name: debugging
description: Use when a bug, crash, wrong image, wrong number or unexpected behaviour appears, when a failure looks impossible given the code, or when tempted to theorise about a cause without data, in a repository.
---

# Debugging

Data before theory: a cause is found by measuring the running program. What a user, an issue or a
comment says about the code is a theory too: check it first, and show what contradicts it.

## Order

1. **Check the backlog.** When a failure looks impossible given the code, read the backlog's entries on that path first; some failures belong to a toolchain, driver or vendor library.
2. **Reproduce** with the smallest input and steps.
3. **Instrument** with one temporary readout of the values the next decision depends on, behind
   one flag or in one block. Hand the command to the owner when the program needs their machine
   or eyes; a dispatched worker returns it to the one that dispatched it.
4. **Narrow.** Place each readout so that it splits the possible causes in two; move it, do not
   add more.
5. **Fix the root cause** with a regression test, following `testing`.
6. **Remove the instrumentation** in the same piece of work; no readout remains after the fix.

## Instrumentation

Writes to standard error with the prefix `[DIAG <topic>]`; prints values with units and frame or
step numbers, one line per sample; is the only uncommitted change while it exists, or is in a
commit that the fix removes.

## Defects that stay

A failure that is not this repository's fault, or that it accepts and has a workaround for, is
reported once per cause, with its origin and workaround; `backlog`, step 4, decides on the entry.

Excuses (a theory with no data, repeated questions, stacked workarounds): `references/excuses.md`.
