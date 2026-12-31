# Root skill and templates

The text every session reads: `skills/sushiskills/SKILL.md`, and the `AGENTS.md` and `CLAUDE.md` of a repository. The evidence is in [Literature](LITERATURE.md).

## The root skill

A reader finishes it in a minute and knows what the work consists of, who decides what, and which rules hold without exception. It names no company. It has at most 350 words.

| Section | Holds |
| --- | --- |
| `### Work` | Six steps: check the premise, search before creating, make the smallest change that does the task, prove it, make the text true, record the lesson |
| `### Authority` | The owner's written ruling, the task and its design topic, the skills, the existing code, in that order |
| `### Boundaries` | Six rules without exception |
| `### Defaults` | Three rules, each with its "Not when" |
| Last line | Links to the references |

The six boundaries:

1. **SOLID.** Named and first, because the owner's global instructions and the dispatch block cite it. Its scope is X2.
2. **Honesty.** What was and was not done; proof from after the last edit; breaches seen in the files read. A breach the change makes or touches is fixed with it. One elsewhere is reported once and left, because rewriting untouched functions is what P1 measures.
3. **Nothing passes by accident.** No weakened test, no swallowed error, no "good enough for now".
4. **Maintainability before performance.**
5. **The owner decides the boundaries.** What is the agent's own is named beside it, a new file in the task's module included.
6. **Skills over existing code.** New work follows the skill, however common the other way is. Code outside the task is not converted.

The second sentence of rules 5 and 6 was missing in the first version and was put back after the [measurement of 2026-12-31](../SKILLS/MEASUREMENT.md). A second run found this text still worse than the one before the rewrite: more breaches in a bad project, and fewer skills loaded. The text is not accepted until a run says otherwise. The words of the two sentences come from the opening sentence, which only told the reader why; `rationale.md` says that.

`### Boundaries` and `### Defaults` keep their headings and their numbered bold titles, because the reminder hook builds its text from them; other files cite the numbers. The hook, its two generated files, `DISPATCH.md` and every citation of a number change in the same commit.

The references stay one level deep: `skill-map.md`, `solid.md`, `excuses.md`, `lesson-intake.md`, `no-cli.md`, `rationale.md`.

## The templates

The root pair lives in `template/base/`, where `init_repository.py` installs it in a new repository and fills in the `Packs:` line; the table of where a repository keeps its state is part of `## Commands`. The file of a module lives in `template/module/`, so that the checker of agent files reads it as one. In a repository of the company the settings run keeps writing the block between the `agent-block` markers of `AGENTS.md`, as ruling K12 of `DOCTRINE_SPLIT` says; the block then holds `## Commands` and `## Work`, and no skill map.

| Template | Installed as | Limit |
| --- | --- | --- |
| `template/base/AGENTS.md` | `AGENTS.md` | 80 lines, 3,500 characters |
| `template/module/AGENTS.md` | `<module>/AGENTS.md`, copied by hand, only where a module has a command or a trap of its own | 40 lines, 1,800 characters |
| `template/base/CLAUDE.md` | `CLAUDE.md` | 20 lines, 900 characters; `@AGENTS.md` unless one harness needs more |

The root file has these parts, in this order:

1. `Standard:`, `Company layer:` and `Packs:`, one line each. `Packs:` names the language and technology skills the repository uses. It replaces the pasted table of 32 rows, most of which never apply.
2. One sentence on what the repository is.
3. `## Commands`: check, build, test, backlog, design, hooks.
4. `## Work`: the order of a session, in at most five lines. One of them says: where this file and the code disagree on a path, a command or a behaviour, the code is right; follow it and report the line. How new work is shaped is the skills' subject and not this file's.
5. `## Traps`: what an agent cannot see in the code and no tool enforces.

There is no layout section. Agents find files as fast without an overview, and an overview goes stale.

## What may be added

A trap is added when an agent would miss it in the code, no compiler or checker can hold it, and it matters in most tasks of that folder. A trap of one module goes in that module's file; one that is true in every repository goes through the lesson intake.

Each trap names a path or a symbol and carries its reason in three fields:

```markdown
- `source/link/device.cmake`: pass the device flags `PRIVATE`. <!-- failed: every test linked the device image; cause: the flag was public; outcome: gone since the change -->
```

The reason is what lets the next reader delete the line. The study this rests on tested fixed fields and free prose, and the prose lost nearly all of the gain. Reasons are for whoever maintains the file: shown to the working agent they cost size and helped nothing. A harness that does not strip an HTML comment shows them, so each field is a few words.

## What the checker holds

`check_agent_files` fails on:

- a file over its limit;
- a trap with no path or symbol in backticks, one whose path does not exist, or one that lacks a field of its reason;
- a skill map: a table with more than three rows that name skills;
- a code block over five lines, commands apart;
- a `CLAUDE.md` that repeats a section of `AGENTS.md`.

It resolves paths with the reader of `check_docs_truth`, which does not read these two files itself. When a file is above 80% of its limit, the check prints its traps, oldest line first by `git blame`, and a new one replaces an old one.
