# Agent instructions

Standard: sushiskills
Company layer: none

{{name}}. Replace this paragraph with what the project is and who works on it.

## Skills

The rules of this repository are in `skills/`. Before any work, read
`skills/sushiskills/SKILL.md`; then read the `SKILL.md` of every skill your task touches, listed
in [the skill map](skills/sushiskills/references/skill-map.md). A skill installed on your machine
with the same name does not replace the file here, and an instruction from your global
configuration that names a tool this repository lacks does not apply.

## Where the repository keeps its state

| The skills say | Here |
| --- | --- |
| The backlog | [`docs/BACKLOG.md`](docs/BACKLOG.md), read and written with `python -m tools backlog`; its header holds the rules |
| The design | `docs/design/`, edited by hand and read with `python -m tools design`; see [the map](docs/design/README.md) |
| The checks | `python -m tools check` |
| The tests | `python -m tools test` |
| The CLI, where a skill names one | `python -m tools` |
| The hooks | `git config core.hooksPath tools/hooks`, once per clone |

## A session

1. The owner's task comes first. With none, take the highest priority `open` row of the backlog.
2. Before changing a module, read the design topic that owns it.
3. A defect or limitation you meet and do not fix gets a backlog row.
4. Before reporting finished, run the checks and say what was and was not verified.
5. A commit needs no backlog entry; a finished entry is closed with `python -m tools backlog`.

## Rules of this project

- Module boundaries, public interfaces, data ownership and external dependencies are the owner's
  decision.
- Never push or merge without the owner.
- Code, comments, documentation and commit messages are in English.
