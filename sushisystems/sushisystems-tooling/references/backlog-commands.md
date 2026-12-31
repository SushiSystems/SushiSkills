# Backlog commands and line forms

Read when you need the command for a question or the work-or-issue choice.

## State comes from the command

`<cli>` is the repository's CLI. A repository with none runs the module form of the same
commands, named by the tooling role.

| Question | Command |
| --- | --- |
| What do I do next? | `<cli> backlog next`, with `--json` for an agent |
| What is open, blocked or late in one area? | `<cli> backlog list`, filtered |
| What waits for the owner? | `<cli> backlog decisions` |
| What does one entry say? | `<cli> backlog show <ID>` |
| Which open entries sit on the file I am about to change? | `<cli> backlog here <path>` |
| Does work close, or pile up? (the owner's) | `<cli> backlog flow` |
| Which work has outlived its first two weeks? (the owner triages it) | `<cli> backlog stale` |
| Is the store well-formed? | `<cli> backlog check` |

A markdown file under `docs/backlog/` is a copy of the tool's output that can be out of date; the
command answers from the store.

`backlog next` gives the owner's pins, then the ready entries by priority and age. The command
`backlog close` closes the entry on its own, whatever the commits; `--commit <hash>` names the commit that
did the work. The changelog line it prints names the ID. How a piece of
work is opened and closed is in `AGENT_WORK.md` in `documentation`.

## The commit message

A commit message carries no backlog line. With `K_TESTS_LINE` set the `commit-msg` hook refuses
a `fix` or `feat` commit with no test and no `Tests:` line.

## Work or issue

| What was found | Entry |
| --- | --- |
| Something to build, fix or check, with a scheduled fix and no workaround | `backlog add work` |
| A condition a reader can meet that has a workaround, or a limitation chosen on purpose | `backlog add issue` |
| A fault of a dependency, a toolchain or a sibling that is not the repository's to close | `backlog add issue`, with its origin |
| Something only the owner can rule on | `backlog add work --decision` |

The columns and the rule for a defect a reader meets are in `backlog-store.md`.

## Choosing a priority

The priorities and their limits are in the `backlog` skill, section "Priority", the one location of the limits.
`add work` and `add issue` take `--priority` with no default. `P0` and `P1` also take `--because`:
`data-loss`, `broken-gate`, `regression`, `security`, `no-workaround` or `blocks-work`.

A `P2` or `P3` entry, added or lowered to with `set`, needs the owner. At a terminal the command asks.
In a harness it writes nothing and prints the proposal: pass it on in one line, and after a yes run the
command again with `--approved "<the owner's words>"`. The words stay in the entry's detail file.
Never write words the owner did not say.
