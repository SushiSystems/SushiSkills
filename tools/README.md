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
| `skills/registry.toml` | The layer of each skill, and the one page and heading that owns each subject | - |
| `skills/check_registry.py` | Every skill has a layer, every owner and heading exists, a `model-aid` has its date and reason, and every conformance row has a subject | Repository root |
| `skills/check_language_slots.py` | Each language pack answers the eight slots in its `references/slots.md`, in order and none empty | Repository root |
| `skills/check_skill_snippets.py` | The Python, TOML and JSON examples of the skills parse; a person reads the examples of other languages | Repository root |
| `skills/check_reminder.py` | The reminder the hooks of `claude/` print is the text of the skills, and short enough to be shown whole | Repository root |
| `skills/check_skill_budget.py` | Every `SKILL.md` outside `third_party/`: its body holds at most 800 words, 350 for the root skill, or no more than its entry in `K_SKILL_WORD_CEILINGS`, which falls with its skill; its description holds at most 1,024 characters | Repository root |
| `repository/init_repository.py` | Initialises a repository from `template/` and the generic skills (`<target> --lang python\|rust --ci`; `--update` replaces and deletes only the unedited copies its manifest in the target records) | Repository root |
| `provision/link_skills.py` | Links every skill under `skills/` and `sushisystems/` into each harness's skill folder (`link`), or names each missing or stale link (`check`) | Repository root |
| `tests/` | The tests of `repository/`, `provision/` and `contamination/`, the scripts that write outside this repository or judge what an agent wrote | Repository root |
| `contamination/measure.py` | Gives an agent the same task in a good and a bad repository and records what it added against the skills; [its page](contamination/README.md) says how, and what it costs | Repository root |
| `skills/check_core_closed.py` | No skill init copies cites a skill, script or company tool the new repository lacks | Repository root |
