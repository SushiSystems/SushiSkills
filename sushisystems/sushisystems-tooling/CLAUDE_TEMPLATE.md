# The agent block of a repository's AGENTS.md

Every Sushi repository's `AGENTS.md` carries this block between `<!-- agent-block:begin -->` and
`<!-- agent-block:end -->`, and the settings run rewrites it. `<cli>`, `<backlog>` and `<design>`
become the repository's own commands: `sr`, `sr backlog` and `sr design` in SushiRuntime. A repository
without a module CLI has no build row, and its backlog and design commands are
`python -m sushicore.backlog` and `python -m sushicore.design`. So are those of the two modules whose
alias PowerShell keeps for a command of its own, `sl` and `sp`; their build row has the CLI's long name.

The rest of the file is the repository's: `Standard:`, `Company layer:` and `Packs:`, a sentence on
what it is, and `## Traps`. The checker of agent files holds its size. `apply_settings.py ROOT --check` names
a repository whose block is stale.

````
## Commands

| To | Run |
| --- | --- |
| Build and test, never through CMake, Ninja or CTest | `<cli> build`, `<cli> test` |
| Check, before reporting work as finished | `python -m sushicore.tools check .` |
| See what is open, on a path or next | `<backlog> here <path>`, `<backlog> next` |
| See what a module is meant to be | `<design> owner <path>` |
| Install the hook, once per clone | `python -m sushicore.tools install-hooks .` |

## Work

1. Load `sushiskills` and `sushisystems-specific` first, and the skill of each step when you come to it. The owner's task comes first; with none, take `<backlog> next`.
2. Before changing a module, read its design and its open entries. State is read with the commands above, never from a file or the git log.
3. Finish what the change opens in its own code. The rest gets `<backlog> add`: `P0` or `P1` with `--because`, `P2` or `P3` after the owner's yes with `--approved "<their words>"`.
4. When finished, run `<backlog> close <ID>` and write the changelog line it prints. A commit needs no entry.
5. Where this file and the code disagree on a path, a command or a behaviour, the code is right: follow it and report the line.
````
