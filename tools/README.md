# tools

This repository's side of the shared checkers, which run from the sushicore package with
`python -m sushicore.tools check .`:

| Path | Holds |
| --- | --- |
| `settings.py` | The settings the checkers read for this repository |
| `known_findings.toml` | The findings the checkers accept for now, each with its backlog ID |
| `hooks/pre-commit`, `hooks/commit-msg` | The git hooks; `python -m sushicore.tools install-hooks .` points git at them |

The repository's own tools:

| Path | Does | Runs from |
| --- | --- | --- |
| `tests/test_test_times_settings.py` | The Time table of the testing skill and `K_TEST_TIMES` agree | Repository root |
| `skills/check_skill_budget.py` | Every `SKILL.md` outside `third_party/`: its body, front matter left out, holds at most 800 words, or no more than its entry in `K_SKILL_WORD_CEILINGS`; an entry is lowered as its skill shrinks and removed once the skill fits the budget | Repository root |
| `repository/init_repository.py` | Initialises a repository from `template/` and the generic skills (`<target> --lang python\|rust --ci`; `--update` replaces unedited copies and records them in a manifest in the target) | Repository root |
| `provision/link_skills.py` | Links every skill under `skills/`, `sushisystems/` and `third_party/superpowers/skills/` into each harness's skill folder (`link`), or names each missing or stale link (`check`) | Repository root |
| `skills/check_core_closed.py` | No skill init copies cites a skill, script or company tool the new repository lacks | Repository root |
