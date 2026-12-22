# The backlog and design block of a repository's AGENTS.md

Every Sushi repository's `AGENTS.md` carries this block, between `<!-- agent-block:begin -->` and
`<!-- agent-block:end -->`, with `<alias>` replaced by the CLI of the
repository (`se`, `sd`, `sr`). A repository with no CLI, such as a web application run by `npm`,
has the same commands as `python -m sushicore.backlog` and `python -m sushicore.design`. The block
gives the order of work as commands, not as a pointer to a file. The settings run replaces
`<skill-map>` with one table: each row of the doctrine's skill map, with the Sushi skill
`sushisystems-specific` pairs with its skill. After a change to either, `apply_settings.py ROOT
--check` names each repository whose block is stale.

```
## Backlog and design

1. Session start, when the owner gave no task: `<alias> backlog next`. Take what it gives. A task
   from the owner comes first.
2. What the change opens up in its own code is part of the change: finish it. Only what it cannot
   finish, a ruling of the owner's, a fault elsewhere or a defect in code it does not touch, takes
   `<alias> backlog add issue ...` or `add work ...`: `P0` or `P1` with `--because`; `P2` or `P3`
   only when the owner allows it in the window the command opens.
3. Before changing a module: `<alias> design owner <path>`, and `<alias> backlog here <path>` for
   the open entries on it.
4. Finishing: `<alias> backlog close <ID>`, and the changelog line it prints. A commit needs no
   entry and does not wait on it.
5. Once per clone: `python -m sushicore.tools install-hooks .`.

State is read with these commands. It is never read from a markdown file or the git log.

## Skills

Load `sushiskills` and `sushisystems-specific` before any work. Then load every skill the row of
the task names, before the work; nothing else needs to be read to find them. A task touches
several rows: the change itself, and then its tests, a page that describes it, and
its commit message. Load the skills of every row its steps reach, not only the first. Each is loaded by
its name: a harness with a skill tool calls it, and any other opens `<name>/SKILL.md` in its skill
folder, `~/.claude/skills` or `~/.agents/skills`.

<skill-map>
```
