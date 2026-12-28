# Model routing: phases and excuses

Read this when a row of the dispatch matrix needs its phase, or when you catch yourself using one
of the excuses below. The
rules themselves are in `../SKILL.md`.

## Phases

| Phase | Rows of the matrix |
| --- | --- |
| Plan | Explore: files, patterns, call sites; the design page and the plan |
| Implement | The two spec-complete rows and the one-module row; cross-module integration. A local choice open is a pattern, a split or a bug's cause |
| Review | Both review rows |
| Architecture | The architecture row |

## Excuses

Each excuse is followed by the rule that answers it.

- "This one is small, I will leave the model to inherit." → the matrix, and the `model` field set.
- "`light` failed, I will go straight to `strong` high." → the escalation order, one step.
- "The orchestrator can read these twelve files itself." → a `light` explorer.
- "A stronger model has come out, so I dispatch to it." → the session's model is the ceiling.
