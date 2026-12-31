# Make SushiSkills great again

**Status:** Open — decisions final; the phase table says what is built
**About:** Fixes every contradiction, engineering fault and layering leak in SushiSkills and sets up how it takes in a lesson and stays true.
**Modules:** none

## Problem

SushiSkills records what Sushi Systems has learned, so that the same mistake is not made twice. An audit of its 40 skills, of `claude/` and of the repository's own files found 60 faults, listed with their files in the [problem catalog](PROBLEM_CATALOG.md). They come from ten causes:

1. **More is loaded than helps (S1).** A C++ test task loaded seven skills. Measured gains halve from the fourth skill on.
2. **The split into doctrine and company replaced words only (S2).** CMake, GoogleTest, one harness and the logger's C++ types stayed in skills meant for any language.
3. **C++ habits were given to other languages (S3).** Rust was told to use `source/` and to keep no unit test beside its code, TypeScript to put braces on their own line, and C# was missing from most tables.
4. **One fact had several homes (S4).** Rules moved and their copies did not: 24 contradictions and 14 bugs.
5. **A third of `skills/` was not engineering (S5).** Advertising copy and two guides to street slang.
6. **Reports cost more than they prove (S6).** Pass phrases, size measurements of an empty folder, a window that closes after 55 seconds.
7. **The root skill lists limits and never says what the work is (S7).**
8. **Nothing limits `AGENTS.md` (S8).** A table of 35 skills is pasted into every repository.
9. **Some rules cause what studies of coding agents measure (S9).** A file of tests per header, a comment on each private field and a clean-up of every touched file all enlarge a change.
10. **Subjects are missing (S10).** Untrusted input, secrets, concurrency, the precision of a checker, when several agents help, and how a long session keeps its state.

The owner designed `git-workflow`, `commits` and `build-throughput` for their own needs. They stay as they are, and a skill that contradicts them changes.

## Solution

Correct each fault in the one file that owns its subject, let each language speak its own idiom, shorten what every session reads, and replace prose with a check wherever a check can hold the rule without false alarms.

### The owner's rulings (2026-12-31)

1. Delete `skills/marketing-copy/`, `skills/humanizer/hood_english.md`, `skills/humanizer/hood_turkish.md` and their sources. `humanizer` covers technical English and Turkish.
2. Write `skills/sushiskills/SKILL.md` again, under 350 words and naming no company. A reader learns what the work consists of and how it is done here. `AGENTS.md` pairs it with the company layer.
3. Ship governed `AGENTS.md` and `CLAUDE.md` templates with limits, an admission rule and a checker.
4. TypeScript puts braces on the same line, formatted by Prettier or Biome.
5. `backlog add` asks at a terminal or takes an explicit approval; the desktop window goes.
6. `DOCTRINE_SPLIT` and `SKILLS` are reconciled with this topic when the work ships.
7. Act on bloat and invention in every skill they touch, and back the rules with checks.
8. Close the ten gaps G1 to G10.
9. Merge as few skills as possible, and none unless the evidence asks for it. The evidence speaks against merging, so none is merged. The aim of two or three skills on a task has a source and stays, reached by loading less.
10. The plan runs inline, in one session.

### The decisions

- [Resolutions](RESOLUTIONS.md): one decision per finding, with its phase.
- [Architecture](FOREVER_ARCHITECTURE.md): the layers, the eight language slots, the registry, how a lesson enters, what is checked.
- [Root skill and templates](ROOT_SKILL_AND_TEMPLATES.md): the text every session reads.

## Literature review

[Literature](LITERATURE.md) gives, for each idea, the source, how far it was read, what was taken and what was rejected. Five results changed the first draft:

- **Merging skills costs accuracy, and loading more than three halves the gain** (arXiv 2609.13321, 2602.12670). The handbook packs are gone and the loading rule carries the aim.
- **A short `AGENTS.md` helps** (arXiv 2601.20404). The draft cited this paper for the opposite. What does not help is an overview of the repository, so the template has none (arXiv 2602.11988).
- **Instruction files grow because nobody knows why a line is there** (arXiv 2608.11095). Each trap carries its reason.
- **Most of the extra code agents write is needed, and their tests find bugs** (arXiv 2611.34875, 2612.04613). The minimal diff rule is about production code and asks for no fewer tests.
- **A generic security reminder does little** (arXiv 2502.11844). The rules name the call and the boundary.

One paper the draft cited could not be found, and three of its figures had no source. They are named in the table and no decision rests on them.

## Design

The pages above hold the structure. The order of the phases follows two rules. What will be deleted goes first, so that nobody corrects it. Each skill is then opened once: its contradictions, faults and missing subjects are settled in the same pass. Whatever reads the root skill, the reminder hook above all, changes in the same commit as the skill.

### Set aside

- **Merging into nine handbooks:** the owner's ruling, twice, and the evidence.
- **350 words for every skill:** no source gives the number, and a rewrite can lower success.
- **Moving `claude/` to `harnesses/claude/`:** the owner's global file imports it by path, and the move changes no rule.
- **`skills/core/` and `skills/lang-*`:** the registry records the layer without renaming 33 folders.
- **Renaming `tests/support/`:** 735 files in six repositories, for one name.
- **A second progress file beside `PLAN.md`:** one scratch file holds the plan and its state.
- **Failing a commit on clones or on its line count:** both are wrong too often to block work.
- **Relocating the deleted packs, the pasted skill map, the window and TypeScript's own-line braces:** the owner's rulings.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| 1 | Delete the packs that are not engineering, with every reference to them | planned |
| 2 | Bring each doctrine and company skill to its final text in one pass | planned |
| 3 | Fill the eight slots of C++, Python, Rust, TypeScript and C# in their own idiom | planned |
| 4 | Write the root skill again, with the reminder hook, the dispatch block and every citation of a rule number | planned |
| 5 | Ship the AGENTS.md and CLAUDE.md templates and check_agent_files | planned |
| 6 | Add the registry, the lesson intake and the repository's own checks | planned |
| 7 | Bring the shared checks, the approval of a backlog entry and the conformance rows into sushicore | planned |
| 8 | Measure the result on the benchmark, with trigger queries and the agent faults added | planned |
| 9 | Move the repositories to the new release in tier order | planned |
| 10 | Reconcile DOCTRINE_SPLIT and SKILLS, and release | planned |

## Open questions

None.
