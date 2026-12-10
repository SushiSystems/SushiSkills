# Standard and implementations

Decided by the owner on 2026-12-01, after an audit of SushiCore and 20 repositories found the
skills, SushiCore and the repositories stating the same rules three different ways.

## Roles

| Part | Is | Holds |
| --- | --- | --- |
| `skills/` | The standard | What a repository must have and how it behaves: a backlog read by a command, a checker for each rule. No tool path, flag or count. |
| SushiCore | The hardened implementation | Every role of the standard for Sushi Systems repositories. `sushisystems-tooling` is the one place that maps a role to a SushiCore command. |
| `template/` | The primitive implementation | Every role of the standard for an in-scope repository that is not a Sushi Systems one. Simpler, but the same rules. |

No implementation file is copied from one implementation into a repository of the other. A Sushi
repository gets the time budget reader and the tolerance helper from SushiCore; a template
repository gets them from the template.

A conformance list in `skills/project-tools/references/conformance.md` names each role and its
required behaviour, one row each. SushiCore and the template each test themselves against it, so a
drift fails a check.

## Scope

- A repository is a Sushi Systems one when its `AGENTS.md` declares the company layer.
- In scope: every Sushi Systems repository, and project-rehab, which follows the full standard
  through the template.
- Out of scope: ipekweb, mayagaweb, serkangaripweb, sushifx, sushicars, sushiconverter, project-fs.
- The global `claude/CLAUDE.md` and `DISPATCH.md` name roles only. Concrete commands live in
  `sushisystems-tooling` and in each repository's `AGENTS.md`.

## Backlog

One table of entries with IDs `B-<n>`. The known-issue and remaining-work split goes, and so do
`promote` and `--fix`. An optional `Origin` column keeps where a defect came from. Existing `RW-n`
becomes `B-n`, each `KI-n` takes the next free number, and a one-time `docs/backlog/ID_MAP.md` maps
old to new. Old IDs in git history and changelogs stay as written. Project-rehab's even and odd ID
split per person stays a rule of that repository.

## Rulings

| Id | Subject | Ruling |
| --- | --- | --- |
| K1 | SushiCore minimum version | One value: the CLI pin. `K_TOOLING_MINIMUM_VERSION` equals it and a checker compares them. |
| K2, K3 | Checker list and paths | The standard names no count and no path; `sushisystems-tooling` names the command. |
| K4 | `backlog close --commit` | Documented. |
| K5 | Commit hook | The `commit-msg` hook judges the message; the checkers run through the check command and CI. |
| K6 | Test timeouts | 1 s, 10 s and 120 s per tier, stated apart from the time budgets of 100 ms, 5 s and 30 s. |
| K7, K8 | Budget reader, tolerance helper | Shipped by the implementation, never copied into a repository. |
| K9 | `@see` in the `@file` block | Allowed. |
| K10 | Root CMake | Holds no logic; guards move to `cmake/`. |
| K11 | Licence block URL | `SushiSystems/<Project>`. |
| K12, K13 | The agent block | Lives in `AGENTS.md`, rewritten between its markers on every settings run; `CLAUDE.md` holds `@AGENTS.md`. |
| K14 | `SUSHISYSTEMS_HOME`, `docs/publish.toml`, `docs/.docs_truth_allow` | Named by the skills. |
| K15 | The workspace tool | Exempt from the module manifest, not from the test command. |
| K16 | Single-module layout | `include/`, `source/` and `bindings/` are allowed. |
| K17 | Python floor | 3.11, with the standard `tomllib`. |
| K18 | Licence header project name | Each file names its own project; a checker rejects another. |
| K19 | Project-rehab | Its override of the global rules is removed and its branches follow `git-workflow`. |
| K20 | Logger names in the standard | Roles only. |
