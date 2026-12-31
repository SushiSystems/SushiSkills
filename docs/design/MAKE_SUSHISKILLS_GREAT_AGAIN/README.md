# Make SushiSkills great again

**Status:** Open — audited twice; three questions wait for the owner, and the phase table says what is built
**About:** Fixes every contradiction, engineering fault and layering leak in SushiSkills and sets up how it takes in a lesson and stays true.
**Modules:** none

## Problem

SushiSkills records what Sushi Systems has learned, so that the same mistake is not made twice. An audit of its 40 skills, of `claude/` and of the repository's own files found 60 faults, listed with their files in the [problem catalog](PROBLEM_CATALOG.md). A [second audit](SECOND_AUDIT.md) by six independent readers found 100 more, in the skills, the template's tools and the benchmark. They come from ten causes:

1. **More is loaded than helps (S1).** A C++ test task loaded seven skills. In the one benchmark that counts them, tasks with four or more attached gained about half as much as tasks with one to three.
2. **The split into doctrine and company replaced words only (S2).** CMake, GoogleTest, one harness and the logger's C++ types stayed in skills meant for any language.
3. **C++ habits were given to other languages (S3).** Rust was told to use `source/` and to keep no unit test beside its code, TypeScript to put braces on their own line, and C# was missing from most tables.
4. **One fact had several homes (S4).** Rules moved and their copies did not: 24 contradictions and 14 bugs.
5. **Nearly a fifth of the words in `skills/` were not engineering (S5).** Advertising copy and two guides to street slang.
6. **Reports cost more than they prove (S6).** Pass phrases, size measurements of an empty folder, a window that closes after 55 seconds.
7. **The root skill lists limits and never says what the work is (S7).**
8. **Nothing limits `AGENTS.md` (S8).** A table of 32 rows is pasted into every repository.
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

[Literature](LITERATURE.md) gives, for each idea, the source, how far it was read, what was taken and what was rejected. A second reader compared the page with the papers and found that several figures had been given more weight than they carry. What stands:

- **Fewer skills on a task go with better results, and no study shows the cause** (arXiv 2602.12670). Merging is an open question: one company's merge lost 15 points and won 7 after repairs. No merge is the owner's ruling, and the loading rule carries the aim.
- **The studies of `AGENTS.md` disagree** (arXiv 2601.20404, 2602.11988). It saved time in one and cost more in the other, and did not raise success for Claude Code. It stays short and holds what an agent cannot find.
- **A reason in fixed fields is what lets a line be deleted; a reason in free prose does not** (arXiv 2608.11095).
- **Agents follow an instruction file against the code, even when they see the conflict** (arXiv 2610.30571). One sentence corrects it, and the template has it.
- **Most of the code agents write is needed; what they add beyond it is mostly tests and documentation** (arXiv 2611.34875). The minimal diff rule is about production code and asks for no fewer tests.
- **On SWE-bench Verified every design with several agents did worse than one agent** (arXiv 2512.08296). One agent is the default.

One paper the draft cited could not be found, and three of its figures had no source. They are named in the table and no decision rests on them.

## Design

The pages above hold the structure. The order of the phases follows two rules. What will be deleted goes first, so that nobody corrects it. Each skill is then opened once: its contradictions, faults and missing subjects are settled in the same pass. Whatever reads the root skill, the reminder hook above all, changes in the same commit as the skill. The shared checkers come before the template that copies their rules, the benchmark is repaired before it is believed, and the release comes before the repositories that move to it.

### Set aside

- **Merging into nine handbooks:** the owner's ruling, twice.
- **350 words for every skill:** no source gives the number.
- **Moving `claude/` to `harnesses/claude/`:** the owner's global file imports it by path, and the move changes no rule.
- **`skills/core/` and `skills/lang-*`:** the registry records the layer without renaming 33 folders.
- **Renaming `tests/support/`:** 735 files in six repositories, for one name.
- **A second progress file beside `PLAN.md`:** one scratch file holds the plan and its state.
- **Failing a commit on clones or on its line count:** both are wrong too often to block work.
- **Raising the tier that writes code:** the owner's finding of 2026-12-28 that no routing rule follows from the measurement.
- **"Not for" clauses in descriptions:** they lowered accuracy where they were tried.
- **Relocating the deleted packs, the pasted skill map, the window and TypeScript's own-line braces:** the owner's rulings.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| 1 | Delete the packs that are not engineering, with every reference to them | built |
| 2 | Bring each doctrine and company skill to its final text in one pass | planned |
| 3 | Fill the eight slots of C++, Python, Rust, TypeScript and C# in their own idiom, and write the section on kernels | planned |
| 4 | Write the root skill again, with the reminder hook, the dispatch block, the lesson intake and every citation of a rule number | planned |
| 5 | Bring the shared checks, the approval of a backlog entry, the Rust layout and the conformance rows into sushicore | planned |
| 6 | Correct the template's tools and the init script, fill the same rows there, and replace its AGENTS.md and CLAUDE.md | planned |
| 7 | Add the registry and the repository's own checks | planned |
| 8 | Repair the benchmark, then measure the commits before and after phase 4 beside each other, with trigger queries added | planned |
| 9 | Reconcile DOCTRINE_SPLIT and SKILLS, close the old work folders, and release sushicore and SushiSkills | planned |
| 10 | Move the repositories to the new release in tier order | planned |

## Open questions

Each waits for the owner. Nothing in phases 1 to 5 depends on them, except the two sentences of the third.

1. **The seven work folders under `docs/agent/` (B18).** All say Open; the owner paused one on 2026-11-10, and the licence drafts for closed products wait for a lawyer. Recommended: enter in the backlog what is still wanted (test shards in the C++ repositories, the 600 s limit, J14 of the industrial tests, decisions D5 and D8 of the documentation work, the licence drafts), then delete the folders.
2. **Tests for the init and link scripts (T18).** The ruling of 2026-12-05 keeps tests out of a repository of skills. These two scripts write and delete files in other repositories, and one deleted a file outside its target. Recommended: tests for `tools/repository/` and `tools/provision/` only.
3. **Three sentences in the owner's own skills, unclear and not wrong.** `git-workflow`: `git commit -o <path>` takes the whole file, another session's edits included, against "only your own hunks"; recommended: a file with someone else's edits waits. `build-throughput`, boundary 9: "one run, a rerun included" against "lapses after its run"; recommended: the permission lasts until that build passes. `commits`: name `release` beside `deps` as a scope.
