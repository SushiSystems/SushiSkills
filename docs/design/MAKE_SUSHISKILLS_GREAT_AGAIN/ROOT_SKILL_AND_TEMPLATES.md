# Root skill and templates

The text every session reads: `skills/sushiskills/SKILL.md`, and the `AGENTS.md` and `CLAUDE.md` of a repository. The evidence is in [Literature](LITERATURE.md).

## The root skill

A reader finishes it in a minute and knows what the work consists of, who decides what, and which rules hold without exception. It names no company. It has at most 350 words.

| Section | Holds |
| --- | --- |
| Opening | One sentence: a record of what went wrong once, kept so that maintenance stays cheap |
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
5. **The owner decides the boundaries.**
6. **Skills over existing code.** Code outside the task is not converted.

`### Boundaries` and `### Defaults` keep their headings and their numbered bold titles, because the reminder hook builds its text from them; other files cite the numbers. The hook, its two generated files, `DISPATCH.md` and every citation of a number change in the same commit.

The references stay one level deep: `skill-map.md`, `solid.md`, `excuses.md`, `lesson-intake.md`, `no-cli.md`, `rationale.md`.

## The templates

They live in `template/agents/`. `init_repository.py` installs them in a new repository, and the company layer's settings run fills the commands of an existing one.

| Template | Installed as | Limit |
| --- | --- | --- |
| `AGENTS.root.md` | `AGENTS.md` | 80 lines, 3,500 characters |
| `AGENTS.module.md` | `<module>/AGENTS.md`, only where a module has a command or a trap of its own | 40 lines, 1,800 characters |
| `CLAUDE.md` | `CLAUDE.md` | 20 lines, 900 characters; `@AGENTS.md` unless one harness needs more |

The root file has these parts, in this order:

1. `Standard:`, `Company layer:` and `Packs:`, one line each. `Packs:` names the language and technology skills the repository uses. It replaces the pasted table of 35 skills, most of whose rows never apply.
2. One sentence on what the repository is.
3. `## Commands`: check, build, test, backlog, design, hooks.
4. `## Work`: the order of a session, in at most five lines.
5. `## Traps`: what an agent cannot see in the code and no tool enforces.

There is no layout section. Agents find files as fast without an overview, and an overview goes stale.

## What may be added

A trap is added when an agent would miss it in the code, no compiler or checker can hold it, and it matters in most tasks of that folder. A trap of one module goes in that module's file; one that is true in every repository goes through the lesson intake.

Each trap names a path or a symbol and says why it is there:

```markdown
- `source/link/device.cmake`: pass the device flags `PRIVATE`. <!-- why: a public flag made every test link the device image -->
```

The reason is what lets the next reader delete the line. Files without reasons grew by 226% because nobody could tell which lines still mattered. The harness strips an HTML comment from `CLAUDE.md` before the model reads it, and other harnesses may not, so a reason is one short clause.

## What the checker holds

`check_agent_files` fails on:

- a file over its limit;
- a trap with no path or symbol in backticks, or with no reason;
- a skill map: a table with more than three rows that name skills;
- a code block over five lines, commands apart;
- a `CLAUDE.md` that repeats a section of `AGENTS.md`.

`check_docs_truth` already fails on a path or symbol that does not exist. When a file is above 80% of its limit, the check prints which traps have the oldest reasons, and a new one replaces an old one.
