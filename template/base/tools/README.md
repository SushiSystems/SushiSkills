# tools

Python 3.11 or newer, standard library only. Run every command from the repository root.

| Command | Does |
| --- | --- |
| `python -m tools check` | Runs every checker, then every step of `steps.toml`; prints only findings and failed steps |
| `python -m tools test` | Runs the steps marked `test = true` |
| `python -m tools run-tests <folder> [--size small\|medium\|large\|all] [--junit <file>]` | Runs the `unittest` cases of a folder by `K_TEST_SIZE`, ends a case at its timeout (1, 10, 120 s), fails when no case ran, and judges the budgets |
| `python -m tools budget <junit>... [--size <size>]` | Judges a JUnit run against the budgets: 100 ms small, 5 s medium, 30 s large, 600 s for a pre-merge run |
| `python -m tools backlog next\|list\|show\|here\|add\|set\|close\|check` | Reads and writes `docs/BACKLOG.md`; `add` and `set` ask the owner at the terminal for a `P2` or `P3`, or take their words with `--approved`; `close` prints the changelog line, `check` also names the late entries |
| `python -m tools design list\|show\|owner\|check` | Reads the topics under `docs/design/` |
| `python -m tools commit-msg <file>` | Checks the subject, the test of a `feat` or `fix` and the pages that follow the changed files; the `commit-msg` hook calls it |
| `git config core.hooksPath tools/hooks` | Installs the `commit-msg` hook, once per clone |

In a Rust repository, `check` also refuses a file under `tests/` that no test binary reaches, and,
once `steps.toml` sets `[crate_layers]`, a dependency of one crate on a higher or the same tier.

A test module sets `K_TEST_SIZE` to `small`, `medium` or `large`; a case without it fails the run.
A test over its budget is listed in `tests/budget_exemptions.toml` as `[[exemption]]` with `test`
and `backlog`, the ID of an open entry; the exemption fails once the test takes under half its
budget.

A finding the repository cannot fix yet is listed in `tools/known_findings.toml` as
`[[finding]]` with `finding` (without its line number), `count` and `backlog`. The list only
shrinks: the check fails when it is longer than in the last commit, its parent or the last commit the
remote holds.

`steps.toml` and this file belong to this repository. A step is `name`, `command`, `requires` (a
path whose absence skips it) and optionally `test = true` and `junit`, the report its test runner
writes, whose times are held to the budgets. The same file holds the checkers'
settings; the comments in it name each table. The other files come from SushiSkills;
`init_manifest.json` records them, and they are updated from there, not edited here.

`conformance.py` maps each row of the standard's conformance list to the checker or command that
fills it.
