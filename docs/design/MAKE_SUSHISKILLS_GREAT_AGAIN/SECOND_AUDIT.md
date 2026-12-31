# Second audit

What six independent readers and my own runs found on 2026-12-31, after the first draft of the [catalog](PROBLEM_CATALOG.md) was settled, with the decision and the phase for each. The faults of this topic's own pages were corrected in place. **Seen** says how a fault was confirmed: `run` means it was triggered, `source` that the tool's or the standard's documentation was read, `read` that both sentences stand in the files, `reported` that a reader proved it from the code and nobody has triggered it yet. A `reported` fault is triggered before it is corrected.

## Contradictions (X25 to X61)

| ID | Where | Fault | Seen | Phase | Decision |
| --- | --- | --- | --- | --- | --- |
| X25 | `api-stability`, `sibling-library.md`, `sushisystems-dependencies` | Repositories upgrade "one at a time" and "move together" | read | 2 | Tier order, one commit per repository. A mixed state is allowed while a named upgrade is open and is a defect afterwards |
| X26 | `gpu-development`, `testing/references/sizes.md` | A test on the real device is `large` in one file and `medium` in the other; `large` runs on no CI runner, so kernel tests would leave CI | read | 2 | `testing` owns sizes: a kernel against its host reference is `medium`, on the software device in CI and on the real one locally; scale and speed are `large` |
| X27 | `continuous-integration` | One prose commit marked `[skip ci]` skips the run for all code pushed with it: GitHub reads every commit message of the push. The owner pushes several commits at once | source | 2, 10 | The marker goes. The `push` trigger gets `paths-ignore` for prose, which judges all files of the push |
| X28 | `debugging`, `DISPATCH.md`, `multi-agent-work`, `model-routing` | Debugging needs a running program and a dispatched worker may not run one | read | 2, 4 | The orchestrator runs; a worker returns the probe, the command and what each result would mean |
| X29 | `testing/references/sizes.md`, `running.md`, `continuous-integration` | Acceptance needs killed mutants, and mutation runs only when the owner asks | read | 2 | Killed mutants count where the owner asked for the run |
| X30 | `documentation/AGENT_WORK.md`, `backlog` | Planned and unfinished work must be an entry, and is not among the cases that allow one | read | 2 | `backlog` step 4 gains "work the owner planned", with the owner's priority |
| X31 | `project-tools`, `documentation/DESIGN_FORMAT.md` | A design's status is the owner's decision, and turns `Shipped` by itself | read | 2 | Only `Withdrawn` and `Superseded` are the owner's |
| X32 | `sushiskills`, `storage-discipline`, `unlinked-cleanup` | Every deletion waits for the owner, and scratch must be deleted unasked | read | 4 | What waits is deleting what you did not create |
| X33 | `continuous-integration` | A red `main` is fixed at once, and is reverted first | read | 2 | Fix at once; when the first fix fails, propose the revert. Either push is the owner's |
| X34 | `multi-agent-work`, `commits` | A worker told to commit may not write the pages the commit needs | read | 2 | Only the orchestrator commits |
| X35 | `DISPATCH.md` rule 10, `multi-agent-work` | A worker names the manual lines it updated and may not write the manual | read | 4 | It names the page and the lines the change makes false |
| X36 | `model-routing`, `multi-agent-work` | A failed test starts escalation, tests run once at the end, and the ladder has no last step | read | 2 | Checkers and the review of the diff give the signal. After the last allowed step: stop and ask |
| X37 | `model-routing/references/rationale.md`, `AGENT_WORK.md`, `multi-agent-work` | Design is never dispatched, and a worker returns its design | read | 2 | Never dispatched; the other sentences go |
| X38 | `storage-discipline`, `build-throughput` | A second build tree is forbidden, and each configuration has its own | read | 2 | `storage-discipline` forbids a tree beyond those `build-throughput` names |
| X39 | `repository-layout/TESTS.md`, `testing/references/architecture.md` | Shared test code has two homes | read | 2 | Four steps in one place: a port's fake beside the port's tests, a helper of one owner in that owner's folder, a helper of several in `tests/support/`, code with promises of its own as an internal module |
| X40 | `backlog`, `AGENT_WORK.md`, `commits` | The close runs apart from the commit that must hold its changelog line | read | 2 | Close first; its line goes into the commit |
| X41 | `template/base/AGENTS.md`, `backlog` | The template orders an entry the skill allows only with permission | read | 6 | It points to `backlog` step 4 |
| X42 | `design`, `AGENT_WORK.md` | The topic map must be read and must not be | read | 2 | Through the design command; the map only where there is none |
| X43 | `design`, `DESIGN_FORMAT.md` | `verified` needs a recorded run and nobody says where | read | 2 | In the body of the commit that moves the phase |
| X44 | `versioning-and-release`, `build-throughput`, `continuous-integration` | The release steps build no Release tree, omit the `large` output, and tag a commit CI has not run, though a tag never moves | read | 2 | Proposal with the `large` output, release commit, Release build and package check, push by the owner, green CI, tag |
| X45 | `backlog` step 2 | Every open entry on a touched file becomes yours to close | read | 2 | Close those your change finishes |
| X46 | `testing`, `testing/references/workflow.md` | Every agent runs tests, and an agent runs `large` ones the owner should start | read | 2 | Whoever holds the single run; the agent names the `large` filter, the owner starts it |
| X47 | `testing/REVIEWING.md` | A sample is run again "until the verdicts agree", with no end | read | 2 | Two rounds, then the owner rules |
| X48 | `unlinked-cleanup` | Code called only by its own test is both linked and unlinked | read | 2 | A test is not a caller |
| X49 | `claude/README.md`, `CLAUDE_TEMPLATE.md` | One skill per task, and the skills of every row at once | read | 4 | The skill of the step at hand |
| X50 | `logging` | A failure is logged where handled, where the helper makes it, and at the boundary | read | 3 | Once, where the status is made at a boundary; callers forward it |
| X51 | `logging` | "Never per element", beside two examples of it at `TRACE` | read | 3 | The examples log a pass and its count |
| X52 | `api-stability`, `INTERNAL_MODULES.md`, `cpp-code-style` | Everything under `include/` is public, internal modules and `Detail` included | read | 2 | Public is what is installed and outside `Detail` |
| X53 | `platform-portability` | Its export macro breaks its own rule on platform checks | read | 2 | The export header is named as the exception |
| X54 | `source-comments`, `testing/references/oracles.md` | A derivation belongs beside its value, and a body comment has one line | read | 2 | The derivation goes in the test's own block comment |
| X55 | `rust-code-style`, `python-code-style` | A crate-wide `#![allow]` and a public `K_LOGGER` break the sentence above them | read | 3 | Both exceptions are named |
| X56 | `dependencies` | Rejects any SDK that restricts redistribution, which is CUDA and most Unity packs | read | 2 | An SDK the build needs is apart from one that ships. What ships keeps the rule; the other is the owner's decision per package |
| X57 | `documentation` | The root README needs a `Describes:` line its fixed shape has no place for, and a link that breaks where the backlog is one page | read | 2 | It is exempt, and links "the backlog page" |
| X58 | `sushiskills` | Nothing says what continues when the owner does not answer | read | 4 | Finish what does not depend on the answer; report the rest as open |
| X59 | `git-workflow` | "Only your own hunks", with a command that takes the whole file | source | 2 | The owner's ruling: a file that also holds another session's edits waits |
| X60 | `build-throughput` | A single permission covers a rerun, and lapses after its run | read | 2 | The owner's ruling: it lasts until that build passes |
| X61 | `commits` | `deps` is the one other scope, beside the example `chore(release)` | read | 2 | The owner's ruling: `release` is named |

## Engineering faults (E13 to E40)

| ID | Where | Fault | Seen | Phase | Decision |
| --- | --- | --- | --- | --- | --- |
| E13 | `file-formats` | The version is read before the byte order is known: version 1 reads as 16,777,216 | run | 2 | Little-endian always, written in the format's page; no marker |
| E14 | `file-formats` | No rule for a damaged or hostile file | read | 2 | A count, offset or size is checked against the bytes left before anything is allocated, its product for overflow, its nesting for a limit. Damage returns a status |
| E15 | `file-formats` | A crash while saving destroys the old file | read | 2 | Write a temporary file in the same folder, flush it, replace the target in one call |
| E16 | `gpu-development` | Promises rules for writing kernels and has none | source | 3 | A section of five: memory outlives the last command that uses it; a barrier is reached by every work-item or none; two running kernels never share a written location; `fp64`, 64-bit atomics and local memory size are asked of the device; asynchronous errors are handled |
| E17 | `cpp-code-style`, `build-throughput` | Read literally, `std` types are forward-declared, which is undefined behaviour | source | 3 | Own types only; a `std` or third-party type has its header included |
| E18 | `unity-project-layout` | An `Editor` folder inside an assembly has no special meaning, so its code enters the player build. A namespace ending in `.Editor` hides `UnityEditor.Editor` | source, run | 3 | `Editor` and EditMode assemblies include the Editor platform only; the namespace ends in `.Editing` |
| E19 | `dependencies` | An "exact version" in `Cargo.toml` is a range, and no rule asks for a lock file | source | 2, 3 | The lock file is committed and the build uses it unchanged (`--locked`, `npm ci`); what exact means is said per ecosystem |
| E20 | `cpp-code-style` | The blank line it wants in an empty body is one the formatter may remove | source | 3 | The shape stays; the page names the setting, `KeepEmptyLines.AtEndOfBlock` |
| E21 | `logging` | The model error handler logs `WARN` and returns a failure | read | 3 | `ERROR` |
| E22 | `logging` | A value holding a line break forges a second record (CWE-117). SushiLog already writes a space for one; the other control characters pass | source, read | 3, 10 | The logger or the formatter replaces both; an entry in SushiLog's backlog for the rest |
| E23 | `rust-code-style` | No `_` arm on an enum, which the compiler refuses for a foreign `#[non_exhaustive]` one | run | 3 | Enums of the workspace |
| E24 | `rust-code-style` | Keep the source error, and show no third-party error: a public enum shows its fields | read | 3 | The source is a private field, reached through `source()` |
| E25 | `rust-code-style` | The lint list misses string slices, which panic inside a character | read | 3 | `string_slice = "deny"` |
| E26 | `rust-code-style` | A kept task handle hides the panic it holds | source | 3 | Each handle is awaited and its result handled, or aborted; a `select!` branch loses nothing when dropped |
| E27 | `cpp-code-style` | No path for a constructor that fails, for `bad_alloc`, or for an interface specified with exceptions such as SYCL 2020 | read | 3 | A factory returns the status; a specified interface throws what its standard says; failed allocation is not converted |
| E28 | `cpp-code-style` | `_ASSERT`, `_VERIFY` and `_FATAL` are never told apart | read | 3 | Which survive a release build is stated; none checks outside input |
| E29 | `cpp-code-style` | "C++17 until C++20", while SushiSYCL is C++26 | read | 3 | The standard the repository declares |
| E30 | `cpp-code-style` | Nothing on ownership, dangling views or callbacks that outlive their target | read | 3 | No owning raw pointer; a view never outlives its call unless the type says so; who ends a callback is part of its contract |
| E31 | four language skills | Nothing on numbers: overflow, narrowing, fast-math, integers above 2^53 | source | 3 | One line in each pack |
| E32 | `typescript-code-style` | `strict`, floating promises and unchecked parsed JSON are not mentioned | source | 3 | `strict`, `no-floating-promises`, parsed data is `unknown` until validated |
| E33 | `unity-project-layout` | C# has names and folders only | read | 3 | Its slots add destroyed objects, event unsubscription, native memory, `async void` and exceptions |
| E34 | `api-stability` | The list of binary breaks names layout and signature only | source | 2 | Adds virtual functions, base classes, enumerator values and inline bodies |
| E35 | `platform-portability` | `path::string()` on Windows converts to the code page and may lose characters (WG21 P2319) | source | 2 | Pass the `path`; text for people or files comes from the UTF-8 call |
| E36 | `python-code-style` | "Costs nothing when the level is disabled" is false: the arguments are evaluated | run | 3 | Formatting is skipped; a costly argument is guarded |
| E37 | `python-code-style` | Nothing on resources, subprocesses or unsafe loaders | read | 3 | `with`, a limit on each subprocess, no `shell=True` on outside text, no `pickle` or `yaml.load` on outside data |
| E38 | `api-stability` | The deprecation warning blames the library | source | 2 | `stacklevel=2` |
| E39 | `typescript-code-style`, `cpp-code-style`, `gpu-development` | One example calls a method it never defines and evicts on a replace, one uses a member it lacks, and one exception can never apply | read | 3 | Corrected; the exception is deleted |
| E40 | `versioning-and-release` | A dependency upgrade that closes a vulnerability releases nothing | read | 2 | It counts as a patch |

## Stale facts and dead names (B15 to B26)

| ID | Where | Fault | Seen | Phase | Decision |
| --- | --- | --- | --- | --- | --- |
| B15 | sushistack `services/bump.py` | `hub bump` runs `tools/check_all.py`, which no repository has, and reports success unchecked | read | 10 | Runs `python -m sushicore.tools check .`; until then the page says to run it by hand |
| B16 | `checkers.md`, `checker-contract.md` | Name `check_backlog_trailer`, which does not exist, and miss `check_unlinked` and `check_sushicore_pin` | read | 2 | Corrected |
| B17 | `shared_settings.py`, `ci.yml` | The minimum is 0.26.0 and every CLI needs 0.32.4, so CI checks this repository with an older set | read | 5, 7 | The minimum is read from the repository's `cli/pyproject.toml`; the pin in CI is raised with the sushicore release |
| B18 | `docs/agent/` | All seven work folders say Open, and the backlog is empty | read | none | The owner's ruling: the folders stay as they are |
| B19 | `CLAUDE_TEMPLATE.md` | `sl` and `sp` are PowerShell's own `Set-Location` and `Set-ItemProperty` | run | 6 | Those two repositories get the `python -m sushicore.backlog` form |
| B20 | `settings_sync.py` | Does not see a constant bound by an import and would append it twice | reported | 5 | Parsed with `ast` |
| B21 | `cmake-build.md` | Names a command that does not exist, and asks for three parts that already ship | read | 2 | Corrected |
| B22 | `terms.txt`, `sushisystems-logging` | The lists of products and of logger projects miss SushiSYCL, SushiProfiler, SushiWeb and others | read | 2 | Completed |
| B23 | `docs/CONTRIBUTING.md`, `GLOSSARY.md`, `NOTICE.md`, `README.md`, `docs/README.md`, `DOCUMENTATION_STYLE_GUIDE.md`, the two `DOCTRINE_SPLIT` pages, `survey.md`, `roles-and-commands.md`, `INTERFACE.md`, `sushisystems-licence` | Sentences about places, versions and definitions that are false today | read | 2, 9 | Each corrected from its source |
| B24 | `claude/hooks/remind_doctrine.py` | Nothing runs its `check`, so a stale reminder stays | read | 7 | The check command runs it |
| B25 | `test-shape.md`, `root.md`, `TESTS.md`, `rationale.md`, `tree.md`, `elements-and-checking.md`, `commits` | Pointers to a list, a section or a table that is elsewhere or gone | read | 2 | Corrected |
| B26 | `generic_turkish.md` and its sources | "Dahası" is banned and recommended; three source numbers are used twice | read | 2 | Banned; renumbered |

## Tools and template (T1 to T18)

| ID | Where | Fault | Seen | Phase | Decision |
| --- | --- | --- | --- | --- | --- |
| T1 | `tools/repository/init_repository.py` | `--update` deletes any path the target's manifest names: a line `../victim/file.txt` with the right digest deleted a file outside the repository | run | 6 | A key is deleted only when it is one init owns and resolves inside the target |
| T2 | template `backlog/command.py` | `set` reads, waits for the owner, then writes the old copy over what others wrote | read | 6 | Ask first; read and write under a lock |
| T3 | template `check_layering.py` | `from acme import app` and `import os, acme.app` cross a forbidden boundary unseen | run | 6 | `ast` for Python, whole statements for the others |
| T4 | template `check_commit_message.py` | Amending the message of a `feat` that has its test is refused | run | 6 | An empty change list is compared with the parent commit |
| T5 | template `check_commit_message.py` | A merge is judged as one new change | reported | 6 | Skipped while a merge is in progress |
| T6 | template `check_logging.py`, `comment_rules.py` | `std::printf`, `sys.stdout.write`, a `print` after `if`, and `TODO` at the end of a line pass | run | 6 | Read by syntax for Python; the C++ list gains the `std::` forms |
| T7 | template `settings.py`, `check_source_comments.py` | A byte-order mark in `steps.toml`, or one undecodable page, ends the check in a traceback | run | 6 | One reader, `utf-8-sig`, and a finding that names the file |
| T8 | template `languages/python/steps.toml` | A repository started with Python and C++ fails its own first check | run | 6 | The step needs a test file, not a folder |
| T9 | template `conformance.py` | Claims C10 for cited paths, and the timeouts and budgets of C15 and C16, and does neither | run, read | 6 | Built, or the row says it is not filled |
| T10 | template `known_findings.py` | "Only shrinks" cannot fail in CI | reported | 6 | Compared with the merge base |
| T11 | template `docs_follow.py` | A move hides the old path from the pages that describe it | reported | 6 | `--no-renames` |
| T12 | template `check_workflows.py` | Passes a repository whose workflows never run the check | reported | 6 | Fails when none does |
| T13 | template `design/topic.py`, `check_test_mirror.py` | A path written with `.\` or an ending slash gives a wrong answer; `compile_` tests are refused | reported | 6 | One function normalises paths |
| T14 | template `run_tests.py` | A hang outside a case never ends, and zero tests pass | reported | 6 | A limit on the run; zero tests fail |
| T15 | template `store.py`, `queries.py`, `edits.py`, `check_docs_layout.py` | Rows after a blank line are ignored, a source with a space is cut, links are parsed in two places | reported | 6 | Corrected; one reader of Markdown |
| T16 | `tools/provision/link_skills.py` | `Path.is_junction` needs Python 3.12 and the floor is 3.11 | read | 7 | Guarded |
| T17 | `init_repository.py` | `--update --ci` and `--update --lang` report success and add nothing; language files cite a `LICENSE` that is not there | reported | 6 | Refused with a message; the line is rewritten |
| T18 | `tools/repository/`, `tools/provision/` | The code that overwrites and deletes files in other repositories has no test | read | 6, 7 | The owner's ruling: these two folders have tests |

## The benchmark (M1 to M8)

[`MEASUREMENT`](../SKILLS/MEASUREMENT.md) compared matching cases by hand, so M1 does not change what it concludes; the tool alone would have. Phase 8 repairs the tool before it measures anything.

| ID | Fault | Seen | Decision |
| --- | --- | --- | --- |
| M1 | `report.py` pools all cases of an arm, so arms that ran other cases are compared. On the recorded held-out runs it sets 9 of 24 against 6 of 14, which reads as worse; on the two cases both arms ran it is 9 of 16 against 6 of 14, which is better | run | Shared cases only, stratified by case |
| M2 | A record names neither the commit of the skills nor the rules that judged it; two days with different texts are both `skills` | read | Commit, a digest of rules and cases, and the date |
| M3 | The work folder's name lacks arm and model, so a second run deletes the first one's folders | read | Both are in the name, with a run ID |
| M4 | Cases are chosen because they failed and compared with that same run, which stops when "the answer is clear"; both favour the change | read | A baseline run beside it, and a session count fixed before the start |
| M5 | Failed sessions leave the count, and the good repositories and the guard are never compared | reported | Both are printed and part of acceptance |
| M6 | A review is recorded under the author's harness; `--arm none` is accepted and ignored on two harnesses | reported | Stored apart; refused |
| M7 | The rules mislabel: a `run_export` helper is a test, `wing` is found in "drawing", "will block" is history, a file that does not parse is clean | reported | Each corrected with the example that showed it |
| M8 | One locked folder loses the rest of a paid run; agent code runs with the owner's rights at acceptance; a search over the answer files is not noticed | reported | One runner for `measure.py`, `review.py` and `chain.py`, which each own a copy of the pool and its guard today; one result at a time, an empty environment, all tool inputs inspected |
