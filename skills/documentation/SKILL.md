---
name: documentation
description: Use when creating, editing, moving or archiving any file under docs/ or a module README in a repository, when adding, renaming or removing a public name, a signature, a header path, a CLI command or a behaviour a page may describe, when recording a spec, plan, report, design decision, backlog item or changelog entry, or when unsure where a written fact belongs.
---

# Documentation

One location per kind of fact. Read `references/tree.md` before adding to `docs/`; `references/root-readme.md` for the root README.

## Placement

Use the first item that applies.

1. One module's fact: its `README.md`.
2. Work to do or a reader-visible defect: the backlog (`backlog`).
3. What will be built and why, as a spec, proposal, analysis or design: the design topic that
   owns the path, from the first draft (`design`).
4. Finished work: nowhere; delete it once its decisions are in the topic.
5. Otherwise the manual: `getting_started/`, `architecture/`, `guides/`, `reference/`.

A piece of work adds no file under `docs/` for itself: its plan is in the session's scratch
folder and its report is the reply (`AGENT_WORK.md`). Write no page, summary or section that nobody
asked for and no rule here requires.

Formats: `DESIGN_FORMAT.md`, `AGENT_WORK.md`, `CHANGELOG_FORMAT.md`. Findings, markers, excuses: `references/manual.md`.

## Keeping the manual true

A false page is a defect of the change that made it false: code, pages, design status and changelog go in one commit.

- A changed public name, signature, header path, command or behaviour: `git grep -n <old name> -- '*.md'`, fix every hit in that commit.
- Names, paths and examples in a page exist in the source.
- Edit by replacing: delete the old paragraph, say what is, never what was, drop a section whose subject is gone.
- An architecture page says only what exists: no progress, history or plans (`landed`, `will`, a phase).

## Size and one location

| Page | Maximum |
| --- | --- |
| Root `README.md` | 120 lines |
| Manual page | 600 lines |
| Module README | 800 lines |
| Design document | 400 lines |

A repeated paragraph is a sentence and a link.

## Pages follow what they describe

A manual page, the root README apart, names what it describes within its first twelve lines: ``**Describes:** `src/a.py` ``. A commit changing a described file updates the page or ends with `Docs: <page> unchanged (<reason>)`.

## Facts with one location

A fact two pages state has one location and an id; link before quoting. Location: `<!-- fact:begin ID -->` to `<!-- fact:end ID -->`. Quote: `quote:begin/end ID`, holding the same text. Paraphrase: `<!-- follows: ID -->`. A commit changing a fact needs each following page or a `Docs:` line.
