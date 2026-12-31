# GPU development: why each rule holds, and excuses

Read this to learn why a rule of `../SKILL.md` exists, or when an excuse from the list below comes to
mind. A reason grants no exception: a case the rules do not cover is the owner's.

## Why

- **Device code linked once per process.** A device link (bitcode link, post-link, device code
  generation, assembler) is the cost of a compile, and a static archive repeats it in every
  executable that links it.
- **Device-link options stay private.** Exporting device-link flags `PUBLIC` on a shared library,
  or attaching them to a host-only target that only reads accelerator headers, forces every test
  and downstream executable through the device linker even when it owns zero device objects.
- **Tests link shared libraries, not raw device archives.** Bypassing shared libraries to reach
  unexported symbols in static archives repeats the entire device link in every test, probe and
  benchmark executable.
- **Development builds target the machine's active compute device.** Each extra target is another
  full device pass in every device unit and every device link; emitting code for an unused
  integrated GPU adds a third pass across the whole tree.
- **Bounded device-link parallelism.** Leaving parallel link jobs unset serialises every split
  device module, while sizing it from total physical RAM spawns more concurrent backend codegen
  processes than free memory holds beside other admitted edges and spills to the page file.
- **Device code stays optimised.** Unoptimised device code makes the tests that exercise it
  unusable.
- **A kernel is compiled where it is owned.** A header-only kernel is compiled, for every device
  target, in every unit that launches it. Splitting instantiations per data type bounds each unit's
  compile peak and incremental rebuild scope. Toolchains whose device `<cmath>` headers declare
  external device symbols require relocatable device code, so disabling it fails at compile time.
- **Kernel rules.** A device reports none of these by itself: freed memory, a barrier some work-items
  skip, and a race each give a right answer on one device and a hang or a wrong number on the next.
- **A bundled object enters the cache after a trial.** A wrong hit is a missing kernel at run time
  that no build step reports.
- **Device units with large memory peaks are not batched.** The memory peak of a device unit grows with the batch.

## Excuses

- "The shared library linked in seconds, so the device link is cheap." → count its device images:
  a device driver that never sees the archives (`/WHOLEARCHIVE` passed through `-Xlinker`) links
  an empty device image, and every kernel is missing at run time.
- "The cache makes it faster, so device objects go in too." → the trial first.
- "The shared library exports its device-link flags `PUBLIC`, just in case a caller needs them." →
  keep them `PRIVATE`; a caller with its own device units declares its own device link.
- "Disabling relocatable device code will skip the device link." → check whether the toolchain's
  device math headers declare external device symbols first; if they do, compilation fails.
- "No GPU here, so the test counts as passing." → skipped.
