# Agent instructions

Standard: sushiskills
Company layer: sushisystems
Packs: python-code-style

SushiSkills holds the engineering rules of Sushi Systems, written as skills that agents and people load; it follows them itself.

## Traps

- `skills/`, `sushisystems/`, `claude/`: an edit reaches every agent on this machine when it is saved, not when it is committed. Finish and check a rule before you leave it. <!-- failed: a half-edited checker reached SushiEngine; cause: other repositories read this working tree; outcome: tools now come from a package, skills are still linked -->

<!-- agent-block:begin -->
## Commands

| To | Run |
| --- | --- |
| Check, before reporting work as finished | `python -m sushicore.tools check .` |
| See what is open, on a path or next | `python -m sushicore.backlog here <path>`, `python -m sushicore.backlog next` |
| See what a module is meant to be | `python -m sushicore.design owner <path>` |
| Install the hook, once per clone | `python -m sushicore.tools install-hooks .` |

## Work

1. Load `sushiskills` and `sushisystems-specific` first, and the skill of each step when you come to it. The owner's task comes first; with none, take `python -m sushicore.backlog next`.
2. Before changing a module, read its design and its open entries. State is read with the commands above, never from a file or the git log.
3. Finish what the change opens in its own code. The rest gets `python -m sushicore.backlog add`: `P0` or `P1` with `--because`, `P2` or `P3` after the owner's yes with `--approved "<their words>"`.
4. When finished, run `python -m sushicore.backlog close <ID>` and write the changelog line it prints. A commit needs no entry.
5. Where this file and the code disagree on a path, a command or a behaviour, the code is right: follow it and report the line.
<!-- agent-block:end -->
