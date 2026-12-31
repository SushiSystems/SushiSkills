# Glossary

| Word | Meaning |
| --- | --- |
| Skill | One rule set in its own folder, under `skills/` for any organisation and under `sushisystems/` for this one, loaded by an agent when its task matches the description |
| Checker | A module of the shared tooling library, or a repository's own script under `tools/`, that reads a repository and reports where it breaks a skill; it never rewrites a file |
| Checker rule | One function in a checker, named `rule_<what>`, registered in the checker's table |
| Work folder | `docs/agent/<YYYY_MM_DD>_<WORK_NAME>/`, the files of a piece of work opened before the folder closed to new work |
| Orchestrator | The session that plans, dispatches, reviews and commits a piece of work |
| Worker | An agent given one task, one file set and one acceptance criterion by the orchestrator |
| Dispatch block | The numbered rules in `claude/DISPATCH.md`, which every worker reads because its prompt opens with a line naming that file |
| Language slot | One of the eight subjects every language pack answers in its `references/slots.md`, in the same order |
| Model aid | A rule that makes up for what a model does today; the registry holds its date and what was seen, and it goes when a run without it shows nothing worse |
| Tier | A layer in a repository's module order; a module may depend only on tiers below its own |
| Doctrine split | Keeping the company-neutral skills in `skills/` apart from everything specific to Sushi Systems, which lives under `sushisystems/` |
| Make SushiSkills great again | The design topic that audited every skill, tool and page of this repository and gave each subject one owner |
| Test size | `small`, `medium` or `large`, by what a test touches; the `testing` skill gives each size its timeout and its time budget |
| Company layer | The skills under `sushisystems/`, each loaded beside the doctrine skill it completes |
