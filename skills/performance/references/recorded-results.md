# Performance: recorded results

Read this before writing or changing a number in `docs/reference/BENCHMARKS.md`. How the number is
taken is in `measurement.md`; this file says what it takes to publish it.

## Boundaries

1. **Reproducible from the repository.** Always commit everything that produced a published
   number: the program, its options and the command that runs it. This includes the other side of
   a comparison. A baseline whose harness is not in the repository is not published.
2. **The raw output is committed.** Every published cell is derived from a file the benchmark
   program wrote, kept unedited under `applications/benchmarks/<name>/results/`, or under
   `applications/benchmarks/results/` when several programs feed one page. The page links the file.
3. **The environment travels with the number.** Always record the date, the CPU and, where used,
   the device and its driver, the operating system, the compiler and flags, the build type, and the
   version or commit of the project and of each baseline.
4. **Losses are published with wins.** Never drop a measured case from a comparison because of its
   outcome. A case that could not run keeps its row, with the reason.
5. **One session per table.** Never put numbers from different builds, machines or sessions into
   one comparison table. A later measurement gets its own table and names its raw file. A
   before-and-after history is labelled as history and ranks nothing.

## The page

`BENCHMARKS.md` has these sections, in this order. A section with nothing in it is left out.

1. **Summary**: what is compared with what, and where the project leads and trails.
2. **Reproduce**: the commands, and links to the raw files.
3. **Test bed**: the environment of boundary 3.
4. **Method**: run and sample counts, the timed region, the correctness check, the interval on each
   ratio, and every difference between the two sides.
5. **Results**: one section per workload or family, each stating its input sizes, its unit and
   whether lower or higher is better.
6. **Known gaps**: each case where the project trails, with the measured cause or the words "cause
   not measured", and the backlog entry or design phase that answers it.

## Defaults

1. **A ratio names its direction.**
   **Rule:** a ratio column says which side is divided by which and which side of 1 is better, and
   the two absolute numbers stand in the same row or in a linked table.
   **Not when:** the column is a unitless quantity the benchmark measures directly, such as
   occupancy.

2. **Refresh as a whole.**
   **Rule:** a change that moves a published number re-measures the whole table it is in and
   replaces its raw file in the same commit.
   **Not when:** the new measurement answers a separate question, which is a new table under
   boundary 5.
