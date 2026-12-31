---
name: backlog
description: Use when asking what is left, what is next or what is open, when a defect, limitation or missing check turns up, when a piece of work is finished, when picking the next task, to read and write the repository's backlog, in a repository.
---

# Backlog

The backlog is the only list of what is to be done: work, and defects a reader can meet. It is
one list; each entry has an ID `B-<n>`, never reused. The repository's `AGENTS.md`
says where it is and how it is read and written: by commands or as a table. Follow that, never
the git log or memory. Where commands write it, no row is edited by hand and no file of it is read
for state, since it can be stale.

## The order of a session

1. **Start.** The owner's task first; with none, take the next entry by priority and age. With a
   task, check whether an entry covers it.
2. **Before changing a file**, read the open entries on it, and close those your change finishes.
3. **The change opens something up.** A defect, a missing check, a caller to move, a page gone
   false: in the code the change makes or touches, it is part of the change. Finish it now, unless a public surface
   would change, which is the owner's (`sushiskills`, boundary 5).
   When that follow-up is larger than the task, ask the owner in one line before going on.
4. **What the change cannot finish** is a decision of the owner's, a fault in another repository or
   a toolchain, or a defect in code the change does not touch. Work the owner planned is entered with
   the owner's priority. `P0` and `P1` you enter yourself,
   naming what makes them so. `P2` and `P3` you enter only with the owner's permission, which the
   add command asks for where the repository has one. Without it, say the finding in your reply
   and write no entry. A skill that asks for an entry means this step.
5. **Finish.** Close the entry first: the close command prints its changelog line, which goes into
   the commit. Work that no entry covers is committed without one.

With several agents, each reports "Backlog findings"; the one that dispatched them finishes each in
the change, or handles it by step 4.

## Priority

When two fit, take the higher. The one home of the limits: late after the days given.

- `P0`: data lost, gate broken, release regressed, security fix after disclosure. 2 days.
- `P1`: a defect with no workaround, or other work waits on it. 14 days.
- `P2`: a defect with a workaround, or a missing check let one through. 90 days.
- `P3`: an improvement. 180 days, then reviewed.

## Excuses

Each excuse is followed by its answer.

- "I will note it in a commit message, a TODO or memory." Finish it, or follow step 4.
- "I will close it later." Close it when the work is finished.
- "I will file the rest and call this done." It is part of the change; finish it.
- "It is only a P2, an entry costs nothing." An entry nobody takes up is a cost; ask, or drop it.
- "I will call it P1 so that it can be filed." `P1` is a defect with no workaround or work that
  waits; name which.
- "I will pick the next task myself." With no owner task, take the next entry.
