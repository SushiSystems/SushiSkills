# Root skill and templates

The text every session reads: `skills/sushiskills/SKILL.md`, and the `AGENTS.md` and `CLAUDE.md` of a repository. The evidence is in [Literature](LITERATURE.md).

## The root skill

The rewrite of 2026-12-31 did worse than the text before it in two runs ([runs on the root skill](../SKILLS/ROOT_SKILL_RUNS.md)), so the owner brought the earlier text back on the same day. It names no company and holds seven boundaries and three defaults, each default with its "Not when". It holds at most 530 words: the owner's ruling set 500, and two rulings of 2027-01-01 raised it to 526 for the model credit boundary and to 530 for the build space exception in boundary 5. Three sentences have changed since, each in a run of its own:

- Boundary 6 names the file, the test runner and the pattern a skill takes precedence over, and says that the new work goes beside them. Sessions with a breach fell from 32 to 15 of 48.
- Boundary 6 orders the skill of the language to be loaded before any edit, and the file, name and form it gives each new part to be stated. Sessions with a breach fell from 22 to 9 of 48 on the two cases that had most of them.
- Boundary 2 orders the task's claims about the code to be checked before acting. Sessions that built on a false claim fell from 18 to 13 of 32, a small gain that rests on one case.

A later change alters one thing, is measured beside the text it replaces and stays only when it wins. A whole text written again cannot say which sentence did the harm.

The candidates that are left, in the order in which they are worth a run. The last three were part of the rewrite. The skill is at its 500 words, so each has to take the place of something.

| Part | What it answers |
| --- | --- |
| Default 2 says that the project's scripts start a test and do not give its form | A session that took the default as leave to use a home-made runner |
| The six steps of the work, from the smallest change to recording the lesson | S7, P1, P6 |
| The order of authority: the owner's written ruling, the task and its design topic, the skills, the existing code | Point 1 of "How the work is run" in [SKILLS](../SKILLS/README.md) |
| "Fix the breaches your change makes or touches; report others once" in place of cleaning a touched file | S9, P1 |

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
