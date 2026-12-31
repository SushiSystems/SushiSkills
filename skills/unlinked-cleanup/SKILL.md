---
name: unlinked-cleanup
description: Use when work turns up a SOLID breach or an unneeded dependency, or something nothing references - a file, skill, page, function, test, setting, dependency or section that no code, link, build, install or caller uses - or a count, name or path that no longer matches what it describes, in a repository.
---

# Unlinked cleanup

Unlinked: nothing references it (code, build, install, link, index, caller), or a count,
name or path in prose no longer matches. A test is not a caller: what only its own test uses is
unlinked, and the test goes with it. Kinds: `references/detail.md`.

Never unlinked (kinds in `references/detail.md`): a public surface (removal follows
`api-stability`); an entry point run by name by a tool, hook, CI workflow or user; history; a
file another repository reads.

## The order

1. **Prove it.** Search name, path, extensionless file name and dynamic forms
   (`references/detail.md`). Keep output; one empty search proves nothing.
2. **Ask.** One question names every item, its searches and what its deletion also deletes. No
   deletion before the answer. A kept item gets a link, or goes to `backlog`, step 4.
3. **Delete all of it**: the thing and all that exists only for it (tests, settings, index rows,
   sections, links). An outdated fact is corrected, not deleted.
4. **Check** fully; fix a failure before the commit, never by restoring half the removal.
5. **Commit separately**, with a subject naming the removal.

What the change itself left unused is no find: it goes in that change, without asking.
Task first; mid-task finds are asked once, at its end.

## During a cleanup

Every `sushiskills` rule holds. An interface left with one implementation stays when it is a seam, at
input, output or a module's edge; elsewhere the implementation replaces it. Code that loses its last test was not unlinked: ask. Pages naming
the removed thing change in the same commit. Fix a broken link; keep its target. Nothing outside
the repository (installed copy, setting, cache, other repository) goes without its own approval.

## SOLID breaches seen

`sushiskills`, boundary 2, says which breaches the change fixes itself. Every other one follows the
order: prove (file, line, principle, cost), ask once in the same question with the smallest fix, fix
separately, tests first. A kept one goes to `backlog`, step 4. "None" only beside the files read.

## Subagents

A subagent deletes only what its own change left unused. Its report carries "Unlinked found" (with searches) and "SOLID
breaches" (file, line, principle, cost), never empty without the files read. The orchestrator
proves each again, asks once, and runs or dispatches the cleanup.

Read `references/excuses.md` when a cleanup seems obvious or urgent.
