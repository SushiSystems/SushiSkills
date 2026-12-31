# Agent instructions

Standard: sushiskills
Company layer: none
Packs: {{packs}}

{{name}}. Replace this sentence with what the project is and who works on it.

## Commands

| To | Run |
| --- | --- |
| Check, before reporting work as finished | `python -m tools check` |
| Test | `python -m tools test` |
| See what is open, on a path or next | `python -m tools backlog here <path>`, `python -m tools backlog next` |
| See what a module is meant to be | `python -m tools design owner <path>` |
| Install the hook, once per clone | `git config core.hooksPath tools/hooks` |

The backlog is [`docs/BACKLOG.md`](docs/BACKLOG.md), written by its commands only. The design is under
[`docs/design/`](docs/design/README.md) and is written by hand. Where a skill names the repository's
CLI, it is `python -m tools`.

## Work

1. Read `skills/sushiskills/SKILL.md` first, and in `skills/` the skill of each step when you come to it; one of the same name on your machine does not replace it. The owner's task comes first; with none, take the first entry of `backlog next`.
2. Before changing a module, read its design and its open entries.
3. Finish what the change opens in its own code. The rest gets `backlog add`, as step 4 of the `backlog` skill allows: `P2` or `P3` after the owner's yes, with `--approved "<their words>"`.
4. When finished, run the check, then `backlog close <ID>`, and write the changelog line it prints. Pushing and merging are the owner's.
5. Where this file and the code disagree on a path, a command or a behaviour, the code is right: follow it and report the line.

## Traps

<!-- What an agent cannot see in the code and no check holds. One bullet each, naming a path or a symbol, and its reason in a comment: failed: ...; cause: ...; outcome: ... -->
