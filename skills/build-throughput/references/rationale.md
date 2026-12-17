# Build throughput: rationale

Why each rule in [`../SKILL.md`](../SKILL.md) exists. Read this when a case is not covered there,
or when a rule seems to cost more than it saves. The rules themselves are written only in `SKILL.md`.

## Why the setup is engineered

A build is run thousands of times for every time its setup is designed, so the setup is
engineered once, carefully, and measured. A build that spills to the page file, or is stopped
for memory, is slower than one that ran fewer jobs.

## Boundaries

- **One tree per configuration.** Switching configurations never recompiles a tree, and never
  leaves one half-built under the other's flags.
- **Memory decides parallelism.** A constant tuned on a quiet machine runs out of memory on a
  busy one.
- **A build change carries its numbers.** A change made to build faster or with less memory is a
  performance claim.
- **One copy of the build code.** Hand-rolled copies of linker selection, ABI pinning, debug info,
  precompiled headers or device-target flags drift across repositories; one missing flag or leaked
  public link option silently multiplies build times across every downstream repository.
- **A public dependency.** A public edge hands its include directories to every module above,
  transitively. A change to the lower module's headers then recompiles all of them, and the
  first build after the dependency is added recompiles most of the tree.
- **Build once.** A design that adds a million lines changes nothing in this rule. An error costs
  the same to fix whenever it is found, and each build in the middle costs a full compile and
  link, so a build run early adds its full cost to the cost of the final build.
- **Build permission.** A build takes the machine's memory and threads for minutes, and the
  owner shares that machine. A single permission lets the owner approve one run without approving
  later runs; a standing one avoids the same question on every rerun of a long session. The two are kept apart so that "build it" is never read wider than it was said.

## Defaults

- **Measure first.** The edge that costs the most is rarely the one that looks expensive to compile, and every
  other decision is sized from these numbers. `-ftime-trace` or the compiler's equivalent gives
  the time traces.
- **Admission by measured peak.** Units of one kind differ by a factor of three or more in
  memory, so any fixed job count or pool depth is set for the worst unit and leaves cores unused
  the rest of the time. After the passing window the queue is served in arrival order, so no unit waits forever.
- **Code with a large compile cost is compiled once.** A header-only body is compiled, for every target, in every unit
  that uses it; a test file then costs minutes and gigabytes.
- **Compile each source once; gate header checks.** Compiling identical sources for both a shared
  and a static target doubles compile time, and unconditional per-header check units can reach
  nearly half of every development and package build.
- **Shared precompiled headers.** Giving every test library its own precompiled header builds
  dozens of identical copies of the same standard headers; reusing one donor per flag group pays
  that compile once.
- **Debug information sized to its use.** Full debug information multiplies object size,
  compile memory and link time on template-heavy code, and link-time optimisation on test binaries
  pays whole-program link cost for code that never ships.
- **Debug links what Release links.** The libraries below a repository are consumed as Release
  packages; a debug C runtime would need a debug build of the whole stack beneath it and would
  mismatch the packages' heaps. Memory errors are the sanitizer tree's job.
- **A compiler cache.** Branch switches, reconfigures, package hashes and clean builds then pay
  only for what changed; if setup does not provision the cache tool, every repository quietly runs
  uncached. A wrong hit on a bundled object is a defect at run time that no build step reports.
- **Stage runtime dependencies once; preserve unchanged headers.** Per-executable post-build
  scanners add seconds to every link and race when parallel links share an output folder;
  overwriting unchanged public headers during a local package reinstall forces every consumer above
  that package to recompile.
- **Batches for test targets.** Each test file reparses the test framework and the headers it
  tests; batching removes most of that.
- **Secondary products share the tree.** A second tree recompiles every library for nothing and
  doubles the disk the trees take.
- **The platform's own costs.** The scanner opens every object and executable the build writes.

## More excuses

- "Full debug information costs nothing." → measure its memory and link time first.
- "Release is the default because that is what ships." → Debug is the default; Release ships.
