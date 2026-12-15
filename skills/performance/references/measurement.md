# Performance: how a number is taken

Read this before measuring anything whose number will be written down: a `perf` commit, a claim in
a review or a recorded result. A **sample** is one timed execution of the work. A **run** is one
invocation of the benchmark, which takes many samples.

## Boundaries

1. **A wrong answer has no time.** Always check the output of what was timed, outside the timed
   region, against an oracle or a reference implementation. A case that fails the check reports
   the failure in place of a number.
2. **Same work on both sides.** Never compare two numbers unless input, build type, machine,
   timed region and synchronisation point are the same. A difference that cannot be removed
   (another compiler, a launch geometry the other library chooses) is written beside the number.
3. **The timed region is stated and complete.** Always say what is inside the clock: setup,
   allocation, compilation, transfer, submission. Work handed to another thread or device has
   finished before the clock stops.
4. **Noise is not a result.** Never call one number faster or lighter than another unless both
   hold: their quartile ranges do not overlap, and the gap between their medians is larger than
   the gap between two runs of the same build. Otherwise the two are reported as equal.

## Defaults

1. **Sample count.**
   **Rule:** 3 warm-up samples, then 15 timed ones, reported as the median with the lower and upper
   quartile: `2.87 ms (2.84–2.91)`.
   **Not when:** one sample takes over 10 s, where 5 timed samples are reported as the median with
   the minimum and maximum and those stand in for the quartiles; the cold start is what is
   measured, where there is no warm-up and each sample is a new process; or the quantity is
   deterministic (binary size, bytes allocated), where one sample is exact.

2. **Sample length.**
   **Rule:** a sample lasts at least 1 ms. A shorter operation is repeated inside the sample and
   the time divided by the count, which is stated.
   **Not when:** the latency of a single call is what is measured.

3. **Noise by repetition.**
   **Rule:** the same build is run twice in the session, and boundary 4 takes its run-to-run gap
   from the two. For a change this is A/B/A: before, after, before again. For a comparison the
   whole comparison runs again.
   **Not when:** the quantity is deterministic.

4. **Device and process state.**
   **Rule:** every case starts from the same state. Clocks are locked where the machine allows it;
   otherwise cases that leave state behind (a lowered GPU clock, a hot package, a filled cache or
   pool) run each in its own process, and the state is recorded with the result.
   **Not when:** the accumulated state is what is measured, as in a soak or a sustained-throughput
   benchmark.
