# Glossary

| Word | Meaning |
| --- | --- |
| Brick | A unit with one responsibility that can be detached, re-attached and rebuilt without touching its neighbours |
| Skill | One rule set in its own folder, under `skills/` for any organisation and under `sushisystems/` for this one, loaded by an agent when its task matches the description |
| Checker | A module of the shared tooling library, or a repository's own script under `tools/`, that reads a repository and reports where it breaks a skill; it never rewrites a file |
| Checker rule | One function in a checker, named `rule_<what>`, registered in the checker's table |
| Work folder | `docs/agent/<YYYY_MM_DD>_<WORK_NAME>/`, the files of a piece of work opened before the folder closed to new work |
| Orchestrator | The session that plans, dispatches, reviews and commits a piece of work |
| Worker | An agent given one task, one file set and one acceptance criterion by the orchestrator |
| Dispatch block | The numbered rules in `claude/DISPATCH.md`, which every worker reads because its prompt opens with a line naming that file |
| Tier | A layer in a repository's module order; a module may depend only on tiers below its own |
| Doctrine split | Keeping the company-neutral skills in `skills/` apart from everything specific to Sushi Systems, which lives under `sushisystems/` |
| Test time limits | The limits on how long a test, a module's small tests and a pre-merge run take, set in the `testing` skill and read by the project test command; they gate once calibrated |
| Test pipeline | The stages that run a repository's tests (pre-merge, post-merge, nightly, release) and the practices each runs: sizes, the time limits, sanitizers, shuffled parallel runs, fuzzing, coverage |
| Make SushiSkills great again | The design topic covering all audited contradictions, engineering flaws, layering leaks and the permanent self-maintaining architecture for lifelong engineering lessons |
