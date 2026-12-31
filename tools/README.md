# tools

This repository's side of the shared checkers, which run from the sushicore package with
`python -m sushicore.tools check .`:

| Path | Holds |
| --- | --- |
| `settings.py` | The settings the checkers read for this repository |
| `known_findings.toml` | The findings the checkers accept for now, each with its backlog ID |
| `hooks/commit-msg` | The git hook that judges a commit's message; `python -m sushicore.tools install-hooks .` points git at it |

The repository's own tools:

| Path | Does | Runs from |
| --- | --- | --- |
| `skills/check_skill_budget.py` | Every `SKILL.md` outside `third_party/`: its body, front matter left out, holds at most 800 words, or no more than its entry in `K_SKILL_WORD_CEILINGS`; an entry is lowered as its skill shrinks and removed once the skill fits the budget | Repository root |
| `repository/init_repository.py` | Initialises a repository from `template/` and the generic skills (`<target> --lang python\|rust --ci`; `--update` replaces and deletes only the unedited copies its manifest in the target records) | Repository root |
| `provision/link_skills.py` | Links every skill under `skills/` and `sushisystems/` into each harness's skill folder (`link`), or names each missing or stale link (`check`) | Repository root |
| `contamination/measure.py` | Gives an agent the same task in a good and a bad repository and records what it added against the skills; [its page](contamination/README.md) says how, and what it costs | Repository root |
| `skills/check_core_closed.py` | No skill init copies cites a skill, script or company tool the new repository lacks | Repository root |
