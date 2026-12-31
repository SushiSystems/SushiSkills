# Design document format

Read from the `documentation` skill before writing or reshaping a document under `docs/design/`,
and before closing a piece of work that made a decision.

A design document says what is being built and why. It holds the problem, the ruling and its
reason, the literature, the structure, the phases and the open questions. It holds no commit hash,
no measurement log and no dated narrative of who built what; a number that decided a ruling is
written beside the ruling. What a piece of work did is in its commits and its changelog line.

## The document

```
# <Title>

**Status:** <one of the four forms of AGENT_WORK.md>

## Problem
## Solution
## Literature review
## Design
## Phases
## Open questions
```

- Exactly these six `##` sections, in this order. A section with nothing to say says `None.`
- Headings below `##` are free. A `##` section of any other name is a finding: its content belongs
  under one of the six, or out of the document.
- **Problem** is the engineering problem, first, as a reader who knows nothing of the project meets it.
- **Solution** is the approach chosen and why. The owner's ruling and words are written here.
- **Literature review** is the published work, prior art and engine practice the solution rests on,
  with citations. It says what was taken and what was rejected, and why.
- **Design** is the structure: interfaces, data, flows, the SOLID seams, the alternatives set aside and why.
- **Open questions** are what is undecided. An answered question moves into Solution or Design.

## The status line

One line, at most 160 characters. It says where the document stands, never how it got there. A
phase is named by its id in the table below, not described in the status.

## The phase table

`## Phases` holds one table with the columns `Id`, `Phase` and `State`. The ids are the plain
integers 1, 2, 3 in table order. A phase or a plan has no letter code and no nickname. Work refers
to a phase as `<TOPIC> phase <n>`.

| State | Meaning |
| --- | --- |
| `planned` | Not started |
| `building` | Code exists, incomplete or never run |
| `built` | Complete, but no recorded test run or hand check proves it |
| `verified` | A test run or a hand check proves it, recorded in the body of the commit that moves the phase |
| `withdrawn` | Cancelled by the owner |

<!-- fact:begin phase-ships-topic -->
When every phase is `verified` or `withdrawn`, the document's status becomes `Shipped`.
<!-- fact:end phase-ships-topic -->

## The topic and its metadata

The unit of design is the topic: a module (`AUDIO`, `ECS`) or a group of modules (`WEATHER`). A topic has one location, the folder `docs/design/<TOPIC>/`, whose `README.md` is
the design document. Nothing but `README.md` is directly in `docs/design/`.

Topics have two levels: the topic, and the pages and phases under it. A new idea about an
existing topic is a page and a phase in that topic, never a second topic. Clouds are a page of
`ATMOSPHERE`; a matter solver is a page of `MATTER`.

Under the status line, one field to a line, a design document carries:

| Field | Holds |
| --- | --- |
| `**About:**` | One sentence saying what the topic is, for the topic map |
| `**Modules:**` | Required: the paths of the modules the topic owns, separated by commas, or `none` |

**A module belongs to one topic.** A module path is named on the `**Modules:**` line of at most
one topic, and a path inside a module belongs to the topic that names the deepest module holding
it. A topic of no module, such as a release, writes `none` and
carries `**About:**` to say why.

Work refers to a phase as `<TOPIC> phase <n>`; see `AGENT_WORK.md`.

## Size

A design document, the `README.md` of a topic folder, has at most 400 lines. Above that, the
detail that the Design section would hold moves into one page per phase in the same folder.
The pages carry no status and no fixed sections.
