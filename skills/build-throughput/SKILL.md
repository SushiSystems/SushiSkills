---
name: build-throughput
description: Use when deciding when to build or run tests during a piece of work, choosing a build configuration or a build tree, changing how a repository compiles or links (job counts, pools, caches, precompiled headers, unity batches, optimisation or debug-information levels), when a build runs out of memory or takes too long, or when deciding where a large template set is compiled, in a repository.
---

# Build throughput

A build setup is engineered once and measured. Full boundaries, defaults and excuses:
[boundaries](references/boundaries.md). Why: [rationale](references/rationale.md). Build-directory
and build-cache disk space: `storage-discipline`.

## Boundaries

1. **One tree per configuration** (Debug, RelWithDebInfo, Release, each CI job, local variant or
   platform), fixed at creation; the CLI refuses to reconfigure it.
2. **Debug is the default; Release is built for releases.**
3. **Memory decides parallelism.** Free memory never falls under the reserve (1.5 GB unless the
   repository names another); jobs come from measured peaks and free memory at start.
4. **A build change carries its numbers** (`performance`).
5. **Run everything through the CLI** (`sushiskills`, default 2).
6. **One copy of the build code**: tree rule, gate, launcher entries, report and build-system
   policy modules come from the shared tooling library.
7. **A dependency is public only when a public header needs the whole type** (value, member,
   base class, inline body). Else forward-declare, include in sources, keep it private; name the
   header line first.
8. **Implement everything, build once, test once**, after the last line and a green build; never
   per task, module or edit. Fix a build error then, rerun until green. `clang -fsyntax-only` and
   the checkers are not builds. This holds for implementing. Measuring (`performance`), debugging and
   the run before a refactor name their runs and their number first.
9. **A build needs the owner's permission.** Single: one build, reruns included, until it passes. Standing: the
   session, until revoked. A series named with its number is one permission. Never inferred or widened; with neither, ask in one line.

## Defaults

Each holds unless its "not when" applies; read its entry in
[defaults](references/defaults.md) before changing that part of a build.

- Measure first; admit jobs by measured peak, never a constant `-j`.
- Code with a large compile cost is compiled once, in the module that owns it.
- Compile each source once per build; keep standalone header checks opt-in.
- Share precompiled headers across flag-compatible targets; never rebuild one per target.
- Debug information sized to its use; debug links what Release links; no LTO on debug or tests.
- A compiler cache provisioned by setup for deterministic units; unity batches for test targets.
- Stage runtime libraries once per output directory; preserve unchanged public header timestamps.
- Secondary products share the engine's tree unless they need other flags.
- The platform's own costs (Windows scanning exclusions).
