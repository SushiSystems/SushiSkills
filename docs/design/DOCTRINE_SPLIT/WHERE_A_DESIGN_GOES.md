# Where a design goes

## The problem

Agents wrote their designs into work folders, and the design topics stayed as they were. On
2026-12-22 the repositories held 132 open work folders with a spec or a plan, and 42 of those named
a design phase in an `Implements` line. Two rules caused it. The placement list of `documentation`
sent everything an agent wrote to `docs/agent/`, ahead of the item that sent intent to a topic. The
work lifecycle then moved a decision into its topic only when the work closed, and most folders had
not closed.

## The ruling

The owner, 2026-12-22: a design is written into its topic from the first draft, and
`docs/agent/` takes no new folder. A folder that is already open moves its design into the topic
when its work closes.

## Where the files of a piece of work went

`skills/documentation/AGENT_WORK.md` holds the table. The plan moves to the session's scratch
folder, the report to the reply, unfinished work to the backlog entry and its detail file, and the
dispatch lines of `model-routing` to the body of the closing commit.

## Enforcement

SushiCore's documentation layout check refuses a work folder dated 2026-12-23 or later, so the
folders already open keep passing until their work closes. The template's check has no
`docs/agent/` in its tree. SushiCore's `commit-msg` hook names a `SPEC.md` committed without a
change under `docs/design/`, and refuses nothing.

## Set aside

Keeping `SPEC.md` and requiring it to name a phase would still deliver the design to its topic late.
A reminder with no refusal leaves the old path open.
