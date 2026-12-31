# Installing

Clone the repository, then link it into each agent. A linked install stays on the revision
that is checked out; a copied one goes stale.

| Agent | Step |
| --- | --- |
| Claude Code, Codex, Gemini CLI, Copilot CLI | Run `python tools/provision/link_skills.py link` from the repository root once per machine; it links every skill into `~/.claude/skills/` and `~/.agents/skills/`, and `check` names what is missing |
| Any other agent | Point it at `skills/sushiskills/SKILL.md` from the repository's `AGENTS.md`; that file names the others |

## Global instructions

Make `~/.claude/CLAUDE.md` a single import line pointing at `claude/CLAUDE.md`; the exact line
per platform is in [`claude/README.md`](../../claude/README.md).

## Hooks

In a clone of a repository that carries `tools/hooks/`, run `python -m sushicore.tools install-hooks .`
once. Git then refuses a commit message whose subject breaks the grammar, and after an accepted commit
lists the backlog entries and design topics it left as they were. The checkers run through
`python -m sushicore.tools check .` and CI.

## What a linked install runs

A symlinked install reads the working tree. An uncommitted edit to a skill is
live the moment it is saved, and a half-finished one is live too. Commit rule changes before
leaving them.

## Inside a Sushi Systems repository

`AGENTS.md` at the repository root declares this standard, the company layer and the language and technology
skills in its `Packs:` line; `CLAUDE.md` imports it.
