# Doctrine split

**Status:** Open — SushiCore v0.21.0 carries one B-<n> backlog; per-size timeouts, the template and repositories follow (phases 13-15)
**About:** The doctrine in skills/ names no product, company, person or machine; everything specific to Sushi Systems lives under sushisystems/.
**Modules:** `skills`, `claude`

## Problem

The skills in `skills/` are meant to be a global engineering doctrine, but about 145 passages in
34 files name Sushi products (SushiLog, SushiHub, SushiEngine), a company tool (sushicore and its
backlog and design commands), the licence holder, the docs host or a drive path. Technology rules
(Unity layout, GPU test devices, build tools) sit inside general skills. The shared checkers under
`tools/` call sushicore. A reader or an agent outside Sushi Systems cannot use the doctrine without
carrying the company with it, and a company rule changes the doctrine's files.

## Solution

Decided by the owner on 2026-10-30.

1. The doctrine keeps the name `sushiskills` and names nothing specific.
2. Everything specific to Sushi Systems lives under `sushisystems/`, in this repository, tracked.
   Each folder there is a skill (the owner, 2026-11-05): `sushisystems-specific` is loaded with `sushiskills` in every
   Sushi repository and names, for each doctrine skill, the Sushi skill loaded beside it, one per
   subject (`sushisystems-tooling`, `sushisystems-testing`, ...). The doctrine reaches them through
   the repository's `CLAUDE.md`, never by name. It is not git-ignored and not a second repository.
3. The dependency runs one way: the specific skill builds on the doctrine, the doctrine never names it.
   A checker enforces it.
4. Backlog and design are used strictly: state from the repository's CLI, entries written only
   through it, a tracked hook.
5. An agent writes nothing to memory unless the owner asks in that message.
6. A general skill names no engine, vendor, device or build tool. An engine or a device class gets a
   skill of its own, and the language skills name the tools behind the CLI.
7. A page that falls behind its subject fails the commit that caused it (phase 9). A manual page names what
   it `Describes`, a module README describes its folder, and a commit that changes a described file
   without the page fails in the hook and in CI unless the message says
   `Docs: <page> unchanged (<reason>)`. The failure is an error, not a warning.
8. A fact quoted in more than one page has one location and a stable id, never a position in a file. A
   verbatim quote is generated from the home between markers and edited only there, like the design
   views. A paraphrase names the fact it follows, so a change to the fact lists every page that
   cites it. The map is computed by a command from the markers and is never stored (phase 10).
9. A spec, proposal or design is written into its topic from the first draft, and `docs/agent/`
   takes no new folder (the owner, 2026-12-22, phase 16):
   [Where a design goes](WHERE_A_DESIGN_GOES.md).

## Literature review

None.

## Design

Two layers in one repository.

| Layer | Folder | Holds |
| --- | --- | --- |
| Doctrine | `skills/` | Rules any repository can follow. It speaks of "the project's logger", "the project's licence block", "the repository's backlog CLI". |
| Company | `sushisystems/` | Product names, the company CLI and its commands, the licence holder, the brand copy, the module install scheme, the checkers that enforce them. |

Technology rules are a third kind: not company-specific, but not general either. A language already
has its own skill (`cpp-code-style`, `python-code-style`, `typescript-code-style`). An engine, a
device class or a build tool follows the same shape: a skill of its own, named for the technology,
and a general skill refers to it by role only. The general skills name no engine, vendor or device.

The shared checkers under `tools/` take the backlog and design command from a setting. A checker
that enforces a company rule moves to `sushisystems/` with the rule.

`check_agnostic.py` scans `skills/` against a list of patterns kept in `tools/settings.py`; the name
`sushiskills` is allowed.

### Rollout

A change to a shared tool is made in SushiCore and reaches the other repositories as the `sushicore` package at the release their CLI pins; a skill reaches them through the install.
It must not erase a checker a repository changed for itself (backlog entry RW-29), so phase 8 follows it.

### Standard and implementations

From phase 11 on, the skills are the standard, SushiCore its hardened implementation and the template
its primitive one; see [Standard and implementations](STANDARD_AND_IMPLEMENTATIONS.md).

## Phases

| Id | Phase | State |
| --- | --- | --- |
| 1 | A checker fails when skills/ names a product, company tool, person, host or machine path | built |
| 2 | The sushisystems/ folder and the sushisystems-specific skill exist and the layout accepts them | built |
| 3 | Every Sushi Systems rule moved out of skills/ into sushisystems/, the doctrine keeping the neutral rule | built |
| 4 | Technology rules (Unity, GPU devices, build tools) sit in skills of their own, not inside general skills | built |
| 5 | tools/ holds no company-specific checker; the repository's backlog and design CLI is a setting | built |
| 6 | Backlog and design skills, the status-to-command table, the commit-message check and the tracked hook | built |
| 7 | Memory is written only on the owner's request, stated in claude/CLAUDE.md and DISPATCH.md | built |
| 8 | The shared tools and skills reach the other repositories without erasing their local rules | built |
| 9 | Documentation cannot go stale: a change to a documented fact updates every page that links or cites it, enforced by a rule in the hook and in CI | built |
| 10 | A fact quoted in more than one page has one location with a stable id, a verbatim quote is generated from it, and a command lists who cites it | built |
| 11 | The standard names roles only and lists them in one conformance list; global CLAUDE.md and DISPATCH.md name no tool | built |
| 12 | One backlog of B-<n> entries replaces the known-issue and remaining-work split | built |
| 13 | SushiCore carries every conformance row, hardened, and tests itself against the list | planned |
| 14 | The template carries every conformance row for a non-Sushi repository, and project-rehab runs it | planned |
| 15 | Every in-scope Sushi repository passes check on the SushiCore release that carries phase 13 | planned |
| 16 | A design is written into its topic from the first draft and docs/agent takes no new folder | built |

## Open questions

- The marker that gives a fact its id and the marker a quote carries, and which repeated passages
  of the manual are the first facts to give a home (phase 10).
