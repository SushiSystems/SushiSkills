# Installing

Clone the repository, then link it into each agent. A linked install stays on the revision
that is checked out; a copied one goes stale.

| Agent | Step |
| --- | --- |
| Claude Code, Codex, Gemini CLI, Copilot CLI, Antigravity, Grok Build | Run `python tools/provision/link_skills.py link` from the repository root once per machine; it links every skill into `~/.claude/skills/`, `~/.agents/skills/`, `~/.gemini/config/skills/`, and `~/.grok/skills/`, and `check` names what is missing |
| Any other agent | Point it at `skills/sushiskills/SKILL.md` from the repository's `AGENTS.md`; that file names the others |

## Global instructions

Each harness loads global instructions, reminder files, and Python cache variables through its
own configuration files.

### Claude Code

Put a single import line pointing at `claude/CLAUDE.md` in `~/.claude/CLAUDE.md`; the exact line
per platform is in [`claude/README.md`](../../claude/README.md).

In `~/.claude/settings.json`, configure command hooks that print `claude/hooks/session_start.txt`
on `SessionStart` (startup, resume, clear, and compact) and `claude/hooks/prompt_submit.txt` on
`UserPromptSubmit`, and set the Python cache variables under the `env` key:

```json
{
  "env": {
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTEST_ADDOPTS": "-p no:cacheprovider"
  },
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          { "type": "command", "command": "cat <checkout>/claude/hooks/session_start.txt" }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          { "type": "command", "command": "cat <checkout>/claude/hooks/prompt_submit.txt" }
        ]
      }
    ]
  }
}
```

### Codex

Codex reads skills from `~/.agents/skills/`, which `link_skills.py` links.

Codex reads `~/.codex/AGENTS.md` at session start and does not expand `@<path>` imports. Link
`~/.codex/AGENTS.md` directly to `<checkout>/claude/CLAUDE.md` (use an NTFS hardlink on Windows
without Developer Mode, and re-link after a `git` operation replaces the file). The default
combined instruction limit is 32 KiB; adjust the project doc maximum bytes setting in
`~/.codex/config.toml` if a repository's nested files hit it.

Lifecycle hooks load from `~/.codex/hooks.json` or inline `[hooks]` tables in
`~/.codex/config.toml`; keep one form per config layer. To keep Python from writing cache folders
into repositories, set the variables under Codex's shell environment policy in
`~/.codex/config.toml`:

```toml
[shell_environment_policy]
inherit = "all"
set = { PYTHONDONTWRITEBYTECODE = "1", PYTEST_ADDOPTS = "-p no:cacheprovider" }
```

### Antigravity

`link_skills.py` links skills into `~/.gemini/config/skills/`, which the Antigravity App, CLI,
and IDE all read. Antigravity also scans `~/.agents/skills/` at lower priority. The CLI alone
reads `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`, and those take priority over
`~/.gemini/config/skills/`; remove any stale folder or single-root link there if a skill from
`sushisystems/` is missing.

Antigravity reads `~/.gemini/GEMINI.md` globally and does not inline bare `@<path>` imports; it
rewrites them as path pointers. Use Antigravity's `@[label](path)` inline include syntax instead
(each rule file has a 24 KB limit after includes expand, and active rules share a 20,000-token
budget):

```markdown
@[Global rules](<checkout>/claude/CLAUDE.md)
@[SushiSkills doctrine](<checkout>/claude/hooks/session_start.txt)
```

Together those two files are about 11.8 KB, under the 24 KB limit. If you prefer a hook,
`~/.gemini/config/hooks.json` supports `SessionStart`, but it expects JSON containing an
inject-steps array on stdout rather than raw text. Neither `settings.json` nor `hooks.json` sets
process environment variables, so set `PYTHONDONTWRITEBYTECODE=1` and
`PYTEST_ADDOPTS="-p no:cacheprovider"` in the OS or shell environment.

### Grok Build

Grok Build reads `~/.claude/CLAUDE.md` as literal text and does not expand `@<path>` imports,
so place the instructions in `~/.grok/rules/` instead. Grok Build loads every `*.md` file
directly inside `~/.grok/rules/` in every session and follows symlinks there. Do not add
`claude/` to Grok Build's extra rule directories setting: that folder also holds `DISPATCH.md`
and `README.md`, which would then load into every session.

Grok Build's `SessionStart` hook reads only `systemMessage` from stdout, and `UserPromptSubmit`
discards stdout of an allowing hook. Neither injects `claude/hooks/session_start.txt` or
`claude/hooks/prompt_submit.txt` into model context. Place both instruction files as `*.md`
entries under `~/.grok/rules/`:

- `~/.grok/rules/sushiskills-global.md` linked to `<checkout>/claude/CLAUDE.md`
- `~/.grok/rules/sushiskills-doctrine.md` linked to `<checkout>/claude/hooks/session_start.txt`

On Windows without Developer Mode, file symlinks fail with error 1314; use an NTFS hardlink
(`os.link`) on the same drive, and re-link after a `git` operation replaces either file.

To keep Python from writing cache folders into repositories, add these keys to
`~/.grok/config.toml`:

```toml
[env]
PYTHONDONTWRITEBYTECODE = "1"
PYTEST_ADDOPTS = "-p no:cacheprovider"
```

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
