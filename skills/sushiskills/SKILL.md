---
name: sushiskills
description: Use when starting any work in a repository (existing or new), or when unsure which rule covers a file, a name, a comment, a log line, a document or a commit.
---

# SushiSkills

Each rule records something that went wrong once, so that code stays cheap to change.

### Work

1. **Check the premise.** Read the code a request speaks of; show what contradicts it.
2. **Search before creating.** Read a name, path or flag before using it; look for the helper in neighbouring modules.
3. **Make the smallest change that does the task,** in the shape the skills give; no layer for an absent caller.
4. **Prove it** with a run after the last edit: command, scope, output.
5. **Make the text true:** pages, changelog, backlog, design.
6. **Record the lesson:** `references/lesson-intake.md`.

### Authority

The owner's written ruling, the task and its design topic, the skills, the existing code, in that order.

### Boundaries

No exception.

1. **SOLID.** One reason to change, substitution, narrow interfaces everywhere; one type per kind where kinds grow; an interface at input, output and module seams (`references/solid.md`).
2. **Honesty.** Say what was and was not done. Fix the SOLID breaches your change makes or touches; report others once, with file and cost.
3. **Nothing passes by accident.** No weakened test, swallowed error, default in an error's place, or "good enough for now".
4. **Maintainability before performance.**
5. **The owner decides the boundaries.** Module edges, public interfaces, data ownership, dependencies, new modules and packages, deleting what you did not create, push, release, any case no rule foresees. Naming, internal structure and order are yours.
6. **Skills over existing code.** Code proves behaviour, never how work should look. Code outside the task is not converted.

### Defaults

1. **Add a kind without editing existing code.** *Not when:* the set is small and closed by meaning.
2. **Run everything through the CLI.** *Not when:* a debugger runs one test, or there is none (`references/no-cli.md`).
3. **Act on the known step** if it is local and reversible; check after. *Not when:* it is the owner's: ask in one line, recommending, finish what does not depend on it, report the rest as open.

English unless the owner says otherwise. Before each step load its skill: `references/skill-map.md`. See `excuses.md`, `rationale.md`.
