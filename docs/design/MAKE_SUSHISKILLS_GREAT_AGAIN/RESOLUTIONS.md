# Resolutions

One decision for every finding of the [problem catalog](PROBLEM_CATALOG.md), for the nine agent faults (P1 to P9) and for the ten gaps (G1 to G10), with the phase that carries it out. The evidence is in [Literature](LITERATURE.md). The owner's git and build skills stay as they are; where another skill contradicts them, the other one changes.

## Structure (S1 to S10)

| ID | Phase | Decision |
| --- | --- | --- |
| S1 | 2, 3, 4 | No skill is merged. A task loads the root skill, the company skill and the skill of the step at hand; the next one loads when its step begins. A language pack carries its own rules for comments, tests and logging, so that editing one language needs one pack. The root skill has 350 words, every other `SKILL.md` keeps the limit of 800. |
| S2 | 2, 3 | The logger's types and wire format leave `logging` for `sushisystems-logging`. CMake, GoogleTest and CTest detail leaves the generic skills for the C++ pack. `claude/` stays where it is: it already is the adapter of one harness, and the owner's global configuration imports it by path. |
| S3 | 3 | Every language fills the eight slots of [the architecture](FOREVER_ARCHITECTURE.md). C# fills them inside `unity-project-layout`; no new skill is opened. |
| S4 | 6 | `skills/registry.toml` names the one owner of each subject; its checker holds owners and anchors. |
| S5 | 1 | Owner's ruling: `skills/marketing-copy/`, `hood_english.md`, `hood_turkish.md` and their sources are deleted. |
| S6 | 4, 7 | `DISPATCH.md` keeps its thirteen numbers, since the owner's global file cites them, and loses the text that repeats a skill. A worker that wrote no scratch file reports no scratch size. The window goes with E12. The check command stays as it is: it runs 26 checkers in 1.5 s, so the draft's complaint about its process count does not hold. |
| S7 | 4 | Owner's ruling: the root skill is written again, see [Root skill and templates](ROOT_SKILL_AND_TEMPLATES.md). |
| S8 | 5 | Owner's ruling: governed templates and `check_agent_files`. They live in `template/agents/`, beside the files a new repository already starts from. |
| S9 | 2 to 8 | The table of P1 to P9 below. |
| S10 | 2 to 9 | The table of G1 to G10 below. |

## Contradictions (X1 to X24)

| ID | Phase | Decision |
| --- | --- | --- |
| X1 | 2, 7 | A promise decides whether a test exists; the mirror decides where its file goes. No rule asks for a file per header. Conformance row C17 and the mirror checker's `rule_untested_unit` follow. |
| X2 | 2, 4 | SOLID stays by name and first. Single responsibility, substitution and narrow interfaces hold everywhere; open/closed where a set of kinds grows; inversion at input, output and module seams, never per element in a hot loop. An interface with one implementation stays when it is such a seam. |
| X3 | 2 | Only the umbrella's own test and an example of a consumer's program include the umbrella header. |
| X4 | 2, 3 | During development the CLI sets the search path. A package carries the runtime files beside the program. No library is copied beside each test. |
| X5 | 2 | The build downloads nothing. `setup` fetches the test framework too. |
| X6 | 2 | A break across repositories ships in two releases: one adds the new surface and keeps the old, the callers move, the next removes it. |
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
| X20 | 2 | The Python licence block has four `#` lines, as every file and the writer already do. |
| X21 | 3 | A Python module's logger is `K_LOGGER`, in both skills. |
| X22 | 3 | A test's name states its promise; its size is marked as the language's runner reads it. The examples of each pack match its own rule. |
| X23 | 2 | A repository with a workspace tool splits its README build section in two; any other has one block. No manual page names the version. |
| X24 | 2 | A device debugger's tree is a named configuration the owner approved. The escalation order gains `middle` at `low`. A raw benchmark file names its format version in its first line. |

## Engineering faults (E1 to E12)

| ID | Phase | Decision |
| --- | --- | --- |
| E1 | 2, 3 | Every public name carries its contract. A private one carries a sentence only when its name does not say enough. A `//` comment states what the code relies on and does not show: an invariant, a lock order, a hardware fault, a step of the mathematics; it may take a few lines. Why a design was chosen stays in its topic. |
| E2 | 3 | Rust uses `src/`, unit tests in the file they test, integration tests in the package's `tests/`, and `UPPER_SNAKE` constants. |
| E3 | 3 | Owner's ruling: braces on the same line, Prettier or Biome. TSDoc comments, `UPPER_SNAKE` constants, one order for class members. |
| E4 | 2 | The export macro gains a branch for a static build, `<PREFIX>_STATIC`. |
| E5 | 2 | A wrapper is for a library that crosses modules, changes often or does input and output. A stable library of values or mathematics is used directly once the owner accepted it. |
| E6 | 2 | A fake lives in a target only tests link, owned by the port's module. A test may stub one fault. A `small` test receives its log sink. The derived error bound is for numerical kernels; elsewhere a named tolerance states its source. |
| E7 | 2, 9 | The skill states what a log call does once the logger's thread has stopped: it writes directly. The change of constructor in SushiLog is an entry in that repository's backlog, not a skill's text. |
| E8 | 3 | A Unity vendor package is reached through `Integrations/<Vendor>/`, which implements an interface of `Core`. Large assets are in Git LFS with their `.meta` files tracked. |
| E9 | 2 | A new optional field with a default is compatible. `format_version` rises when an old reader would misread the file. The rule is for formats the project owns. |
| E10 | 2 | Writing code starts at `middle`. `light` explores and makes edits a checker proves. A harness with no effort setting ignores the effort. The owner's limits stay. |
| E11 | 2 | At least five processes per side, run alternately; the median of each; a 95% interval on the ratio. A result counts when the interval leaves out 1 and the gap is wider than two runs of the same build. |
| E12 | 7 | Owner's ruling: no window. At a terminal the command asks. Without one it writes nothing and prints the proposal; the agent passes it on, and records the owner's answer with `--approved "<their words>"`, which the entry keeps. |

## Bugs (B1 to B14)

| ID | Phase | Decision |
| --- | --- | --- |
| B1 | 2 | The two backspace characters in `terms.txt` become `\b`, and a test holds that each pattern of the file matches a sample and holds no control character. What the working rule then reports is corrected. |
| B2 | 3 | The example class is `final`; a class that only borrows deletes its copies and needs no five members. |
| B3, B4 | 2 | The logger pages use the `SushiLog` namespace, the C++ pack's own format, and no version history. |
| B5 | 7 | `repository_identity.py` reads TOML with `tomllib`. |
| B6 | 2 | `K_TEST_TIMES` is in the settings page. |
| B7, B8 | 1, 2 | `humanizer` follows its own rules on dashes and spelling, and names no company command or device. |
| B9 to B13 | 2 | Wrong numbers, dead paths, a placeholder, prose in a `Describes:` line and a stale word are corrected. |
| B14 | 5 | The root README has its sections, `AGENTS.md` comes from the template. The untracked folders the draft named do not exist. |

## Agent faults (P1 to P9)

| ID | Phase | Decision |
| --- | --- | --- |
| P1 | 4 | Change what the task needs and nothing beside it. No layer for a caller that does not exist. The four rules that caused extra text go with X1, X2, E1 and the root skill. |
| P2 | 4, 7 | Search the neighbouring modules before writing a helper. `check_duplication` prints clones of 100 tokens or more in changed files and never fails. |
| P3 | 4 | Read a declaration, a path or a flag before naming it. |
| P4 | 2 | Before a package is proposed: its registry entry, its source repository, its age and its licence, each looked up. |
| P5 | 2, 7 | A test is never weakened, skipped or deleted so that a run passes. A test that contradicts the specification is reported, and that is a finished result. The value checker lists removed assertions and new skips in a `fix` or `feat`. |
| P6 | 4 | Proof is a run after the last edit, with its command, scope and output. |
| P7 | 2, 4 | Check what the user, an issue or a comment says about the code before acting on it, and show what contradicts it. |
| P8 | 2 | No page, summary or section nobody asked for. |
| P9 | 2, 4 | An error is returned or logged, never replaced by a default. |

## Gaps (G1 to G10)

| ID | Phase | Decision |
| --- | --- | --- |
| G1 | 2, 3, 7 | `dependencies` holds untrusted packages and rule files; `file-formats` holds readers of untrusted input; each language pack names its own dangerous calls. `check_secrets` fails on private keys and tokens with an issuer's prefix. |
| G2 | 6 | A registry entry is an `invariant` or a `model-aid`; an aid carries the date and the reason it was added. |
| G3 | 4, 5, 9 | The reminder hook changes in the commit that changes the root skill. `link_skills.py` already removes the link of a deleted skill. Repositories follow in tier order. |
| G4 | 2, 8 | A description says "not for" where a neighbour competes. The benchmark gains trigger queries. |
| G5 | 2 | One agent by default; several only for work that splits, under one orchestrator, and never `light` to judge a result. |
| G6 | 3 | Lock order, no lock across a wait, a limit on each wait and stated ownership, as each language writes them. |
| G7 | 2 | Moves and formatting are apart from behaviour. A change is as large as its one purpose. |
| G8 | 6 | Before a rule is added: was the skill not loaded, ignored, missing or wrong? Only "missing" adds text. |
| G9 | 2 | The precision contract is in `project-tools`. |
| G10 | 2 | `PLAN.md` gains a `State` section: rulings, finished commits, what fails, the next step. |
