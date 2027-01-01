# Changelog

## Unreleased

- 2027-01-01 — skills: Assigned build space management to the agent, carved it out of boundary 5, and raised the root word limit to 530 (`storage-discipline`, `sushiskills`, `check_skill_budget.py`).
- 2027-01-01 — skills: Gave the five skills that declare names one acronym rule, `BodyID` and never `BodyId` (the C++, Python, Rust, TypeScript and Unity skills).
- 2027-01-01 — skills: Forbade a model to credit itself or its maker in a commit, and raised the word limit of the root skill to 526 (`sushiskills`, `check_skill_budget.py`).
- 2026-12-31 — template: Stopped the cited path rule from reading a path that starts with `..` as one from the root (`check_repository.py`, `rule_cited_paths`).
- 2026-12-31 — documentation: Removed the Status section from the root README's shape and from the template (`root-readme.md`, `template/base/README.md`).

## v0.2.1 — 2026-12-31

- 2026-12-31 — sushiskills: Added to boundary 2 that a task's claims about the code are checked before acting; sessions that built on a false one fell from 18 to 13 of 32 (`SKILL.md`).
- 2026-12-31 — tools: Added four cases in which the task says something false about the code (`tools/contamination/cases/`).
- 2026-12-31 — sushiskills: Changed boundary 6 to load the language skill before any edit and state what it gives each new part; sessions with a breach fell from 22 to 9 of 48 (`SKILL.md`).
- 2026-12-31 — tools: Raised the word limit of the root skill to 500, by the owner's ruling (`tools/skills/check_skill_budget.py`).
- 2026-12-31 — sushiskills: Changed boundary 6 to name the file, the test runner and the pattern a skill takes precedence over; sessions with a breach fell from 32 to 15 of 48 (`SKILL.md`).
- 2026-12-31 — docs: Recorded 84 and 96 sessions on that change (`docs/design/SKILLS/MEASUREMENT.md`).
- 2026-12-31 — sushiskills: Brought back the root skill, the introduction of the skill map and the reminders from before the rewrite, which measured better (`skills/sushiskills/SKILL.md`).
- 2026-12-31 — docs: Recorded 84 sessions in which the corrected root skill of v0.2.0 did worse than the text before the rewrite (`docs/design/SKILLS/MEASUREMENT.md`).
- 2026-12-31 — tools: Added three held-out cases to the measurement and made the three that a correction had read `develop` (`tools/contamination/cases/`).
- 2026-12-31 — docs: Moved the phases the release proves to `verified` and named what phase 10 waits for (`docs/design/MAKE_SUSHISKILLS_GREAT_AGAIN/README.md`).
- 2026-12-31 — sushisystems-dependencies: Said that `hub bump` moves the `sushicore` CI installs (`sushisystems/sushisystems-dependencies/references/roles-and-commands.md`).
