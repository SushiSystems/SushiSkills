# Design documents and agent work

Read from the `documentation` skill before opening a design document, and before starting or
closing a piece of work.

## One topic, one design document

- `docs/design/README.md` maps every topic to exactly one document. Before writing, look the
  topic up with the design command, or in the map where the repository has none. If a document exists,
  extend it; never open a second one on the same topic.
- A design document has the sections, the one-line status and the phase table of
  `DESIGN_FORMAT.md`. Its second line is its status, in one of four forms. Text may follow the date
  after a full stop.

  | Form | Meaning |
  | --- | --- |
  | `**Status:** Open — <where it stands>` | Intent with work left |
  | `**Status:** Shipped — <YYYY-MM-DD>` | Every phase `verified` or `withdrawn` on that date |
  | `**Status:** Superseded — <YYYY-MM-DD> by <link>` | Replaced by another document |
  | `**Status:** Withdrawn — <YYYY-MM-DD>, <reason>` | Cancelled by the owner |

- A design document is the `README.md` of its topic folder. Above its maximum length (see "Size and
  one location" in `SKILL.md`) the detail moves into one page per phase beside it,
  and the topic map follows. The `README.md` carries the status; the pages carry none.
- The repository's backlog is the only list of open work and the only order. No TODO list,
  roadmap, journal, handover, milestone or priority file is under `docs/` outside `archive/`.
  Phases are in their design document, finished work in the changelog.

## A design is written in its topic

A spec, a proposal, an analysis that ends in a design, or a document of any other title that says
what will be built and why goes into `docs/design/<TOPIC>/` from its first draft, before the
code. A new idea about an existing topic is a page and a planned phase of it; a new topic is
opened only where no topic owns the modules. It is never written beside the topic to be moved
later.

## Where a piece of work writes

| What | Where |
| --- | --- |
| The design | Its topic |
| The plan and its job list | A file in the session's scratch folder (`storage-discipline`) |
| What is left when the session ends | The backlog entry and its detail file |
| The report and review findings | The reply |
| The line of each subagent dispatch | The body of the commit that closes the work |
| A decision, and a number that decided it | The topic |
| Finished work | The changelog line and the commits |

No folder is opened under `docs/agent/`. A folder a repository still holds there is finished as it
stands, its design is moved into the topic, and the folder is deleted at its close. Until then its
first file (`SPEC.md`, else `PLAN.md`, else `REPORT.md`) keeps a status line in the forms above and
its two link lines: `**Implements:**` with `TOPIC phase <n>` items, `**Designs:**` with topics the
work touches without carrying out one of their phases. An item whose topic or phase does not exist
is a finding.

## The order of a piece of work

1. **Open.** Take the backlog entry that covers the work. Where none does, `backlog`, step 4, says
   whether one is added; none is needed to begin. The jobs of a plan are rows of the plan and are no entries. Read the topic that
   owns the modules.
2. **Design.** Write what will be built into the topic and name its phase.
3. **Work.** Move the phase to `building`, then `built`. Record each step where the table says,
   right after finishing it, without asking first or waiting for the end.
4. **Close.** Whoever closes the work closes and adds its backlog entries first, then in one commit:
   writes the changelog lines, moves the phase and dates the design status where it ships, writes the
   decisions the work made into the topic, and updates the module READMEs and manual pages the work
   made false.
5. **Delete.** A design document that is `Superseded` or `Withdrawn`, and a closed folder left
   under `docs/agent/`, is deleted: the version history keeps it. The age is computed from the date
   in the status line, never from a commit date. It is deleted once closed for longer than the
   repository's grace period, or at close where it sets none. A `Shipped` design document stays as
   the record of its decisions and their reasons; what the code now is belongs on the module page.

## Who writes where

Design is never dispatched: the orchestrator writes it into the topic. An agent whose change makes a page it may not write false reports the page and the exact
lines. The one that dispatched it corrects them in the commit that closes that piece of work. A
report of a false page does not correct it.
