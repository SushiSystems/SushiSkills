# Performance: how a number is taken

Read this before measuring anything whose number will be written down: a `perf` commit, a claim in
a review or a recorded result. A **sample** is one timed execution of the work. A **run** is one
invocation of the benchmark in a process of its own, which takes many samples.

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
4. **Noise is not a result.** Never call one number faster or lighter than another unless the 95%
   interval on the ratio of the two sides leaves out 1. Otherwise the two are reported as equal.

## Defaults

1. **Sample count.**
   **Rule:** in each run, 3 warm-up samples, then 15 timed ones, reported as the median with the lower and upper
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
   **Rule:** each side runs in at least five processes, taken alternately: before, after, before,
   after. A run gives one number, its median. The interval of boundary 4 is computed from those medians
   by resampling the runs of both sides, so it holds the noise of both. The run count is chosen before
   the first run; looking and adding runs until the interval leaves out 1 finds a difference that is
   not there.
   **Not when:** the quantity is deterministic.

4. **Device and process state.**
   **Rule:** every case starts from the same state. Clocks are locked where the machine allows it;
   otherwise cases that leave state behind (a lowered GPU clock, a hot package, a filled cache or
   pool) run each in its own process, and the state is recorded with the result.
   **Not when:** the accumulated state is what is measured, as in a soak or a sustained-throughput
   benchmark.
