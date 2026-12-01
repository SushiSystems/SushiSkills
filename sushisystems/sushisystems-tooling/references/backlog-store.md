# Backlog format

Read from the `documentation` skill before reading, writing or closing an entry of the backlog.

The backlog holds what is to be done, as one table of entries per area. An entry is work to
build, fix or check, or a condition a reader can meet and act on: a defect that has a
workaround, a limitation chosen on purpose, or a fault of the toolchain, a dependency or a
sibling. It never holds finished work: the
commit that closes an entry deletes it and writes its changelog line, and what works is in the
root README's `## Status`.

## The store

```
docs/backlog/
    README.md          generated: each area counted by state and priority, and the pins
    backlog.toml       the areas and the owner's pins
    ids.toml           the next number and every number ever closed
    ID_MAP.md          once, after the move to one table: each old RW-<n> and KI-<n> and its B-<n>
    <AREA>.md          one area, holding its table of entries
    detail/<ID>.md     the explanation of an entry that does not fit its row
```

Every file here is written by the repository's `backlog` commands, `<cli> backlog ...`. Nobody edits a
row by hand; `backlog check` fails a file out of the shape the tool writes. A detail file is
prose the author writes, and `backlog close` deletes it with its entry.

The columns, their values, the maximums and the commands are in the
backlog tool's own reference. In short:

| Entry | Columns |
| --- | --- |
| `B-<n>` | `ID`, `Pri`, `State`, `Title`, `Done when`, `Blocked by`, `Source`, `Origin`, `Opened` |

`Origin` is `own` when empty, or `toolchain`, `dependency` or `<repository> B-<n>`. An ID is never
reused. An ID from before the move to one table, `RW-<n>` or `KI-<n>`, is found in `ID_MAP.md`;
git history and old changelog lines keep it as written.

## Which repository owns an entry

An entry is stored in the repository whose commit closes it. A repository that waits on it cites it
by ID and does not copy its text, written `<repository> B-<n>`, the repository being its folder
name. A programme that spans repositories is stored in the backlog of the repository that
coordinates the others, and its entry lists the entries it waits on in `Blocked by`.

## Areas

An area is a module or a subject of the repository, named in upper case words joined by `_` and
listed in `backlog.toml`; `backlog area add` adds one. An area is never a date, a programme of
another repository, a design topic's phase or finished work. Areas are few: a subject with two
entries belongs in the area of the module it changes, and `backlog area merge` joins two.

## States

| State | Means |
| --- | --- |
| `open` | Work to be done |
| `blocked` | Waits on the entries or the external reason in `Blocked by` |
| `unmeasured` | Built work whose acceptance is a run or a measurement rather than a commit |
| `decision` | Waits on the owner's ruling; never given to an agent |

Work whose claim was withdrawn from a design document is `open`. Built work that was never
measured or verified is not a defect; it is `unmeasured` work.

`unverified` is not a stored state. A tool that reads git may show it for work that is committed
but was never built or run, so that such work is not mistaken for finished work. It is derived on
every read, never set by hand, and it is told apart from `unmeasured`, which is stored and means
the acceptance is a run or a measurement.

## Priority and order

The priorities, when each is chosen and when an entry of each is late are in the table of "Choosing
a priority" in the `backlog` skill.

The order is computed, never kept by hand. `backlog next` gives an agent its work: the owner's
pins first, then the ready entries by priority and age. The owner pins at most ten entries with
`backlog pin`; `backlog decisions` lists what waits on the owner.

## A defect a reader meets

A defect a reader can meet is an entry like any other. Its detail file holds the symptom and the
workaround, and a limitation chosen on purpose says so in its `Done when`. An entry whose `Origin`
is not `own` is closed by taking the fix from where it came from; its `Done when` names that, and
it is `blocked` until the fix exists.

A design topic's phases are read with the `design` commands and are not copied into the backlog.
A phase becomes a work entry when its work starts, one entry for the phase, whose `Source` cites
the topic.

## A quarantined test

A quarantined test is a test taken out of the gating stages. It has an entry whose detail file names the test, its
owner and the date it is fixed by, and whose `Done when` is the test back in the gating stages.

## An agent and the backlog

- Read the work to take with `backlog next --json`, never by reading the area files.
- Add what the work found with `backlog add`, and close what it finished with `backlog close`,
  writing the changelog line it prints.
- Before changing a file, read its open entries with `backlog here <path>`. A commit that changes
  the `Source` of an open entry closes it or names it in its `Backlog:` line; the commit-msg hook
  refuses one that does neither.
- A commit opens at most three entries on the files it changes. The rest of its own work is
  finished in it, or kept in the one entry of its work folder.
- A longer explanation goes in the entry's detail file or in the work folder its `Source` cites.
- Two branches that took one ID are resolved with `backlog renumber` after the merge.

## Flow and triage

`backlog flow` measures, over a window, the work opened, closed, closed the day it opened, and
open with a later commit to its `Source`. `backlog stale` lists the work opened more than 14 days
ago with those commits counted. The owner rules on that list as a whole: keep, reprioritise or
drop. An agent may propose the rulings; it never drops an entry on its own.

The repository's check command runs `backlog check`, so a repository's checkers enforce
every rule above that a tool can see. Whether an entry is still true is the fact check in
`project-tools`.
