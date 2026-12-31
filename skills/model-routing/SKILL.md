---
name: model-routing
description: Use when choosing the model and the effort for a session or a subagent dispatch, when deciding whether a task runs inline or in a subagent, when a dispatched task fails and must be re-run, or when recording what a dispatch cost, in a repository.
---

# Model Routing

Model and effort per work, within the limits in `claude/CLAUDE.md`, "Delegation".
Detail: `references/matrix-tables.md`.

## Stack and session

A row names a tier. Rank the models the harness offers now, by its own list, up to the session's model:

- `strong`: the session's model. The owner chose it, so nothing stronger is ever dispatched.
- `light`: the smallest one that uses tools and loads skills.
- `middle`: one between them. With none, its rows run on `strong` at `low`.

With one model only, all tiers are that model and the effort alone changes; a harness without an
effort setting ignores the effort. Every dispatch sets both. The session model is fixed at the start:
the orchestrator runs at `medium` when it plans or runs a plan, `low` otherwise.

## The dispatch matrix

| Work | Tier, effort |
| --- | --- |
| Explore: files, patterns, calls | `light` medium |
| Design pages and plans | orchestrator, medium |
| Spec-complete, one or two files | `light` medium |
| Spec-complete, many files | `light` high |
| One module, a local choice open (pattern, split, cause) | `middle` low; several files: medium |
| Cross-module integration, pattern choice, debugging | `strong` low |
| Review: spec compliance, checker output | `light` high |
| Review: SOLID shape, public surface, humanizer register | `strong` low |
| Architecture: public interface, data ownership, numeric kernel, merge | `strong` high |

The plan decides: it states the change, `light`; the how inside one module is open, `middle`;
the how crosses a module, `strong`. A task matching no row is split; one matching two takes the
more capable.

## The escalation order

A task fails when a checker or the review of its diff refuses it. A fresh subagent re-runs it on the
next step, two at most if the orchestrator says so: 1 `light` medium, 2 `light` high, 3 `middle` low,
4 `middle` medium, 5 `strong` low, 6 `strong` high (owner's limits). After the last allowed step, stop
and ask. A task not yet failed starts on its row.

## Inline or subagent

Three to five tool calls, or a change from what is read: inline. Ten files to read and one to
write, or reading that would fill the orchestrator's context: subagent.

## Token use

A reply is short: done, not done, files changed, verification output. A dispatch names only
needed skills. A `light` area fits its context; a large tree goes to several `light` or `strong` low.

## Recording

The body of the commit that closes dispatched work carries one line per dispatch:

```
dispatch: <task> — <tier> <effort>, <N> turns, <passed|failed, rung R>
```

`R`: step number. `python -m <library>.tools.routing.summarize_dispatches .` sums them. The matrix changes only from those
lines, with a changelog line naming it.
