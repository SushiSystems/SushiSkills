# Resolutions

One decision for every finding of the [problem catalog](PROBLEM_CATALOG.md), for the nine agent faults (P1 to P9) and for the ten gaps (G1 to G10), with the phase that carries it out. The evidence is in [Literature](LITERATURE.md). The owner's git and build skills stay as they are; where another skill contradicts them, the other one changes. The faults found afterwards, with their decisions, are in the [second audit](SECOND_AUDIT.md).

## Structure (S1 to S10)

| ID | Phase | Decision |
| --- | --- | --- |
| S1 | 2, 3, 4 | No skill is merged. The root skill and the company skill are standing text; a step adds one subject skill with its company pair, and the next loads when its step begins. A C++ test then reaches five files where it reached seven. Nothing unloads, so the aim of two or three is approached and not met; phase 8 measures what the difference costs. A language pack carries its own rules for comments, tests and logging. The root skill has at most 500 words, every other `SKILL.md` keeps the limit of 800. |
| S2 | 2, 3 | The logger's types and wire format leave `logging` for `sushisystems-logging`. CMake, GoogleTest and CTest detail leaves the generic skills for the C++ pack. `claude/` stays where it is: it already is the adapter of one harness, and the owner's global configuration imports it by path. |
| S3 | 3 | Every language fills the eight slots of [the architecture](FOREVER_ARCHITECTURE.md). C# fills them inside `unity-project-layout`; no new skill is opened. |
| S4 | 7 | `tools/skills/registry.toml` names the one owner of each subject; its checker holds owners and anchors. |
| S5 | 1 | Owner's ruling: `skills/marketing-copy/`, `hood_english.md`, `hood_turkish.md` and their sources are deleted. |
| S6 | 4, 5 | `DISPATCH.md` keeps its thirteen numbers, since the owner's global file cites them, and loses the text that repeats a skill. Its opening line stays: it is the owner's test that a worker read the rules. The report's headings stay, and an empty one is one word. The `dispatch:` line stays, because `model-routing` changes its matrix only from those lines. A worker that wrote nothing answers rule 7 with "no scratch file". The window goes with E12. `MEASUREMENT` counted 158 processes and 9.5 s of processor time for one check. Phase 5 measured the way out of it and set it aside: with 24 checkers in sushicore, one process each took 4.1 s, all of them in turn inside one process 12.6 s, and eight workers that share them 4.0 s. The time is the checkers' own work, so each keeps its process. |
| S7 | 4 | Owner's ruling: the root skill is written again, see [Root skill and templates](ROOT_SKILL_AND_TEMPLATES.md). |
| S8 | 5, 6 | Owner's ruling: governed templates and `check_agent_files`. They replace `template/base/AGENTS.md` and `CLAUDE.md`, so that one pair exists. |
| S9 | 2 to 8 | The table of P1 to P9 below. |
| S10 | 2 to 10 | The table of G1 to G10 below. |

## Contradictions (X1 to X24)

| ID | Phase | Decision |
| --- | --- | --- |
| X1 | 2, 5, 6 | A promise decides whether a test exists; the mirror decides where its file goes. No rule asks for a file per header. Conformance row C17 changes in the same phase as `rule_untested_unit` of the two mirror checkers. |
| X2 | 2, 4 | SOLID stays by name, first and without exception, because the boundary's own sentence says what each letter asks for: one reason to change, substitution and narrow interfaces everywhere; a type per kind where a set of kinds grows; an interface at input, output and module seams. A hot loop over elements is inside such a seam, so it breaks nothing. An interface with one implementation stays when it is a seam. |
| X3 | 2 | Only the umbrella's own test and an example of a consumer's program include the umbrella header. |
| X4 | 2, 3 | During development the CLI sets the search path. Runtime libraries are staged once per output directory, as `build-throughput` says, and never once per test. A package carries them beside the program. |
| X5 | 2 | The build downloads nothing. `setup` fetches the test framework too. |
| X6 | 2 | A break across repositories ships in two releases: one adds the new surface and keeps the old, the callers move, the next removes it. The order of the move is X25 of the [second audit](SECOND_AUDIT.md). |
| X7 | 2 | The scratchpad is measured with one command on that folder, and only when something was written there. |
| X8 | 2 | `PLAN.md` in scratch is allowed while the work is open and deleted at its close. |
| X9 | 2 | The check command reads and never builds or runs the project's tests. It runs the checkers and the checkers' own tests. The test command is row C15. |
| X10 | 2 | A rationale explains a rule and grants no exception; an unforeseen case goes to the owner. The three files that said otherwise change. |
| X11 | 2 | `commits` owns the commit message; `humanizer` links it. |
| X12 | 2 | `source-comments` owns comments; `humanizer` links it. |
| X13 | 2 | `documentation` owns the design record; `humanizer` drops its section on decision records. |
| X14 | 2 | No em dash in the prose of a repository page. `humanizer` keeps its advice for essays. |
| X15 | 2 | `continuous-integration` owns what runs at which stage; `testing` links it. A push to `main` runs post-merge. ThreadSanitizer runs post-merge, the coverage of the diff is printed pre-merge, full coverage and quarantined tests run nightly. |
| X16 | 2 | The format's own version table names the release each `format_version` shipped in, because the changelog drops old releases. |
| X17 | 2 | A closed work folder is deleted, so the list of history leaves it out. |
| X18 | 2 | `tests/support/` keeps its name and is written down as the one reserved folder under rule 1. Six repositories use it, one in 667 files; renaming it would buy nothing. |
| X19 | 2 | The doctrine names the tolerance helper by its role; the company layer names the file. |
| X20 | 2, 3 | The licence block of Python and of Rust has four lines, as every file and the writer already do. |
| X21 | 3 | A Python module's logger is `K_LOGGER`, in both skills, since Python code in every repository uses the prefix. Rust and TypeScript write constants as their languages do, the logger included: `LOGGER`. |
| X22 | 3 | A test's name states its promise; its size is marked as the language's runner reads it. The examples of each pack match its own rule. |
| X23 | 2 | A repository with a workspace tool splits its README build section in two; any other has one block. No manual page names the version. |
| X24 | 2 | A device debugger's tree is a named configuration the owner approved. The escalation order gains `middle` at `low`. A raw benchmark file names its format version in its first line. |

## Engineering faults (E1 to E12)

| ID | Phase | Decision |
| --- | --- | --- |
| E1 | 2, 3 | Every public name carries its contract. A private one carries a sentence only when its name does not say enough. A comment in a body stays one line that states an invariant. What needs more, such as a lock order or a hardware fault, goes in the block above the function that relies on it, up to eight lines. Why a design was chosen stays in its topic. This keeps the owner's global sentence on comments and the rule on runs of `//` lines as they are. |
| E2 | 3, 5, 6 | Rust uses `src/`, unit tests in the file they test, integration tests in the package's `tests/`, and `UPPER_SNAKE` constants. An in-file test calls what the module offers to the crate, never a private helper, as `testing` asks. Both mirror checkers learn this layout; today they read Rust only under `source/`. |
| E3 | 3 | Owner's ruling: braces on the same line, Prettier or Biome. TSDoc on names, `UPPER_SNAKE` constants, one order for class members. The file opening stays the one the comment checker reads. |
| E4 | 2 | The export macro gains a branch for a static build, `<PREFIX>_STATIC`. |
| E5 | 2 | A wrapper is for a library that crosses modules, changes often or does input and output. A stable library of values or mathematics is used directly once the owner accepted it. |
| E6 | 2 | A fake lives in a target only tests link, owned by the port's module. A test may stub one fault. A `small` test that reads log records uses the logger's scoped capture and never runs beside another that does. The derived error bound is for numerical kernels; elsewhere a named tolerance states its source. |
| E7 | 3 | The skill states what a log call does once the logger's thread has stopped: the calling thread delivers it. SushiLog does so already. The change of its destructor is `B-32` of that repository's backlog. |
| E8 | 3 | A Unity vendor package is reached through `Integrations/<Vendor>/`, which implements an interface of `Core`. Large assets are in Git LFS with their `.meta` files tracked. |
| E9 | 2 | A new optional field with a default is compatible. `format_version` rises when an old reader would misread the file. The rule is for formats the project owns. |
| E10 | 2 | The matrix stays. The owner found on 2026-12-28 that no routing rule follows from the measurement, and the matrix changes only from dispatch records. A harness with no effort setting ignores the effort. |
| E11 | 2 | At least five processes per side, run alternately, their count chosen before the first; the median of each; a 95% interval on the ratio. A result counts when the interval leaves out 1. The interval holds the noise of both sides, so the single A/B/A pair goes. |
| E12 | 5, 6 | Owner's ruling: no window, in sushicore and in the template's `permission.py`. At a terminal the command asks. Without one it writes nothing and prints the proposal; the agent passes it on, and records the owner's answer with `--approved "<their words>"`, which the entry keeps. |

## Bugs (B1 to B14)

| ID | Phase | Decision |
| --- | --- | --- |
| B1 | 2, 5 | The two backspace characters in `terms.txt` become `\b`. `check_agnostic` in sushicore refuses a pattern with a control character, and its test lives there. The routing rows that must name Unity carry its `agnostic: allow` mark; any other line it reports is corrected. |
| B2 | 3 | The example class is `final`, declares the member it uses and deletes its copies. The rule changes with it: a type that borrows deletes its copies, and only one that owns a resource declares all five. |
| B3, B4 | 2 | The logger pages use the `SushiLog` namespace, the C++ pack's own format, and no version history. |
| B5 | 5 | `repository_identity.py` reads the `[module]` table with `tomllib`; the scripts are the package `settings_run`, and `apply_settings.py` beside it starts them. |
| B6 | 2 | `K_TEST_TIMES` is in the settings page. |
| B7, B8 | 1, 2 | `humanizer` follows its own rules on dashes and spelling, and names no company command or device. |
| B9 to B13 | 2 | Wrong numbers, dead paths, a placeholder, prose in a `Describes:` line and a stale word are corrected. |
| B14 | 6 | The root README has its sections, `AGENTS.md` comes from the template, `.pytest_cache/` is ignored. The untracked folders the draft named do not exist. |

## Agent faults (P1 to P9)

| ID | Phase | Decision |
| --- | --- | --- |
| P1 | 4 | Change what the task needs and nothing beside it. No layer for a caller that does not exist. The four rules that caused extra text go with X1, X2, E1 and the root skill. |
| P2 | 4, 5 | Search the neighbouring modules before writing a helper. `check_duplication` prints clones of 100 tokens or more in changed files and never fails. |
| P3 | 4 | Read a declaration, a path or a flag before naming it. |
| P4 | 2 | Before a package is proposed: its registry entry, its source repository, its age and its licence, each looked up. |
| P5 | 2, 5 | A test is never weakened, skipped or deleted so that a run passes. A test that contradicts the specification is reported, and that is a finished result. The commit-msg hook lists removed cases, lost assertions and new skips in a `fix` or `feat`, and refuses nothing. |
| P6 | 4 | Proof is a run after the last edit, with its command, scope and output. |
| P7 | 2, 4 | Check what the user, an issue or a comment says about the code before acting on it, and show what contradicts it. |
| P8 | 2 | No page, summary or section nobody asked for. `documentation` owns it. |
| P9 | 2, 4 | An error is returned or logged, never replaced by a default. |

## Gaps (G1 to G10)

| ID | Phase | Decision |
| --- | --- | --- |
| G1 | 2, 3, 5 | `dependencies` holds untrusted packages and rule files; `file-formats` holds readers of untrusted input; each language pack names its own dangerous calls. `check_secrets` fails on private keys and tokens with an issuer's prefix. |
| G2 | 7 | A registry entry is an `invariant` or a `model-aid`; an aid carries the date and the reason it was added. |
| G3 | 4, 6, 10 | The reminder hook changes in the commit that changes the root skill. `link_skills.py` already removes the link of a deleted skill. Repositories follow in tier order. |
| G4 | 2, 8 | A description names the situation an agent can see. No "not for" clause: in the one study that tried them they lowered accuracy. Two descriptions that compete are told apart by their words. The benchmark gains trigger queries. |
| G5 | 2 | One agent by default, and always for one coupled change; several only for work that splits into files nobody else touches, under one orchestrator. |
| G6 | 3 | Lock order, no lock across a wait, a limit on each wait and stated ownership, as each language writes them. |
| G7 | 2 | Moves and formatting are apart from behaviour. A change is as large as its one purpose. `git-workflow` and `commits` are the owner's, so `multi-agent-work` holds it for plans. |
| G8 | 4 | Before a rule is added: was the skill not loaded, ignored, missing or wrong? Only "missing" adds text. |
| G9 | 2 | The precision contract is in `project-tools`. |
| G10 | 2 | `PLAN.md` gains a `State` section: rulings, finished commits, what fails, the next step. |
