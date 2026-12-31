# Forever architecture

How SushiSkills is structured after Phase 10 so that adding a new engineering lesson takes minutes, creates zero contradictions, stays inside agent attention budgets, retires obsolete model workarounds cleanly, and maintains itself over decades. Root `SKILL.md` and `AGENTS.md`/`CLAUDE.md` templates live in [Root skill and templates](ROOT_SKILL_AND_TEMPLATES.md), pathology defenses in [Agent pathologies](AGENT_PATHOLOGIES.md), and hardening upgrades in [Design gaps and hardening](DESIGN_GAPS_AND_HARDENING.md).

## 1. Three-layer architecture

Every file belongs to exactly one layer, and dependencies point strictly upward (Layer 3 -> Layer 2 -> Layer 1).

| Layer | Location | Owns | Must never contain |
| --- | --- | --- | --- |
| Layer 1: Core engineering doctrine | `skills/core/` (or flat `skills/` tagged `layer = "core"`) | Universal engineering invariants: design principles, testing philosophy, debugging, performance measurement, API stability, file formats, documentation, release process, storage hygiene, owner's git and build policies | Product names, company tools, specific logger APIs, CMake/GTest/CTest/Unity/Cargo/npm specifics, harness paths (`claude/`) |
| Layer 2: Language and technology packs | `skills/lang-*` and `skills/tech-*` | Idiomatic stack rules for C++, Python, Rust, TypeScript, C#/Unity, and GPU/accelerators, each implementing the 8-slot Language Conformance Schema | Company names, SushiCore/SushiHub commands, contradicting Layer 1 invariants |
| Layer 3: Company and harness adapters | `sushisystems/`, `harnesses/` | Sushi Systems specifics (SushiLog C++ interface, SushiHub, SushiCore commands, Apache-2.0 licence blocks, `shared_settings.py`) and thin per-harness adapters (`harnesses/claude/`, `harnesses/antigravity/`) | Duplicate copies of Layer 1 or Layer 2 rules |

Non-engineering writing packs (`skills/marketing-copy/`, `skills/humanizer/hood_english.md`, `skills/humanizer/hood_turkish.md`, and their `research/` files) are deleted in Phase 4 so the repository holds engineering lessons only.

## 2. The 8-slot language conformance schema

Every language pack (`cpp`, `python`, `rust`, `typescript`, `csharp-unity`) implements the same eight named sections in its `SKILL.md` and `references/`. Adding a sixth language (for example Go or Zig) means filling these eight slots once; no core skill ever needs to be edited to add a language.

| Slot | Required content |
| --- | --- |
| 1. `layout` | Idiomatic source, module, and package layout compatible with the language's own build and packaging tool (`CMake`, `pyproject.toml`, `Cargo.toml`, `package.json`, Unity `Assets/`) |
| 2. `style` | Authoritative formatter, linter, naming conventions (idiomatic per language), class/type/module shape, error handling |
| 3. `comments` | Idiomatic doc-comment syntax (`Doxygen`, Google docstrings, `Rustdoc`, `TSDoc`, C# XML) covering public contracts and non-obvious "why" rationale |
| 4. `public-surface` | Exact definition of public vs private surface and exact deprecation syntax for `api-stability` |
| 5. `version-source` | Single authoritative version file for `versioning-and-release` (`CMakeLists.txt`, `pyproject.toml`, `Cargo.toml`, `package.json`, `ProjectSettings.asset`) |
| 6. `paths-and-exports` | Path API (`std::filesystem::path`, `pathlib.Path`, `std::path::Path`, `node:path`, `System.IO.Path`) and binary/package export mechanism (including static+shared switches where native) |
| 7. `testing` | Idiomatic unit vs integration test placement, test runner, size tagging mechanism, timeout wiring, and thread-safe test isolation |
| 8. `logging` | Language-idiomatic logger binding matching Layer 1 logging invariants |

## 3. Context-budgeted skill consolidation

Grounded in `SKILLS/README.md`, IFScale, Lost in the Middle, and Gawande's 5 to 9 item rule, a normal task must load **at most 2 to 3 skills**, never 7.

### Target skill map shape

| Task type | Skills loaded (max 3) |
| --- | --- |
| Implementing or fixing code + tests | 1 language pack (`cpp` / `python` / `rust` / `typescript` / `csharp-unity`) + `engineering-quality` (core + testing + debugging essentials) + optional `sushisystems` adapter |
| Designing, documenting, or releasing | `docs-and-lifecycle` (documentation + design + backlog + release) + `humanizer` (technical prose) + optional `sushisystems-tooling` |
| Performance or GPU work | 1 language pack + `performance` or `gpu-development` |
| Dependencies, portability, or formats | `systems-boundaries` (dependencies + api-stability + file-formats + platform-portability) + 1 language pack |
| Multi-agent orchestration | `agent-ops` (multi-agent-work + model-routing + storage-discipline) + harness adapter |

### Per-skill Diataxis budget

- `SKILL.md`: **at most 350 words**, 5 to 9 killer rules, imperative voice, minimal `Not when` conditionals (target under 15 conditionals across the entire repository instead of 42).
- `references/`: reference tables, edge cases, and **compiled or syntax-checked** code examples. Loaded on demand, never repeated in `SKILL.md`.
- `rationale`: explains *why* a rule exists; explicitly states it grants no exception.

## 4. Rule ownership registry (`skills/registry.toml`)

A single versioned manifest owns the mapping from every conceptual rule topic to its one canonical file, its enforcement level, and its lifecycle tier (Tier A permanent engineering invariant vs Tier B model-era guardrail).

```toml
format_version = 1

[topics."testing.mirror"]
owner = "skills/testing/SKILL.md"
anchor = "test-placement"
kind = "invariant"
enforcement = "checker:C17"
summary = "Mirror sets where a test file lives; promises decide whether a test exists."

[topics."agent.minimal_diff"]
owner = "skills/sushiskills/SKILL.md"
anchor = "engineering-boundaries"
kind = "model-guardrail"
review_on_model_upgrade = true
enforcement = "prose+benchmark:oes"
summary = "Touch only lines required for the task; audit git diff --stat before reporting."
```

Rules of the registry:

1. Every engineering topic key has **exactly one `owner`**.
2. Any other file that mentions that topic cites the key (or links the owner) and never restates the rule.
3. Every entry declares `kind = "invariant"` (permanent engineering truth for humans and all future AI) or `kind = "model-guardrail"` (temporary compensation for current LLM flaws, reviewed for retirement on every major model upgrade so obsolete scaffolding never becomes permanent drag).
4. Deleting or renaming a heading that a registry entry anchors fails the meta-checker before commit.
5. `conformance.md` rows (`C1` to `C23`) reference registry keys, making conformance drift impossible.

## 5. Failure triage and the 4-step lesson intake pipeline

Before adding or editing any prose rule after a real-world agent failure, run **Step 0 (4-Way Failure Triage)** to prevent blind prose accretion:

| Triage result | Action |
| --- | --- |
| 1. Right skill existed but was **not loaded** | Fix the skill's YAML frontmatter trigger and negative triggers (`"Do not use for..."`) and add a regression query to the trigger test suite; add zero new rules to `SKILL.md`. |
| 2. Right skill was **loaded but ignored** | Shorten the bloated card or promote the rule to a compiler flag, linter, or deterministic checker; do not repeat the same rule louder in prose. |
| 3. **Missing engineering lesson** | Run the 4-step Lesson Intake Pipeline below. |
| 4. **Stale or wrong rule** | Fix or delete the rule in place immediately. |

When triage confirms a missing lesson, adding it follows four steps:

### Step 1: Write a 5-line lesson note

Capture only five facts:

1. **What went wrong** (concrete failure, file, or metric).
2. **Root cause** (why it happened, not who made it).
3. **Invariant** (one testable sentence that prevents recurrence).
4. **Scope** (core doctrine, one language pack, or Sushi Systems only).
5. **Contrast pair** (one "looks right, actually wrong, because..." example if prose is needed).

### Step 2: Escalate to automation first (fitness function ladder)

Always pick the highest level on this ladder that works cleanly:

1. **Level 1 (Compiler, type system, or linter flag):** e.g., Rust `#[deny(...)]`, TypeScript `strict`, C++ warning flag, `consteval` literal check. Zero prose added to `SKILL.md`; record the rationale once in the language pack's `references/`.
2. **Level 2 (Fast automated checker rule):** add one `rule_<what>` function to the single-process checker suite and register it in `skills/registry.toml`. Keep `SKILL.md` to one line naming the invariant.
3. **Level 3 (Prose rule + contrast cue):** only when no deterministic check can catch the mistake (architectural judgement, test oracle quality, debugging discipline). Add one concise rule and contrast pair to the **single owning file** in `skills/registry.toml`.

### Step 3: Place in the single owner and link

- Look up the topic key in `skills/registry.toml`.
- Edit the owning file in place (never copy the rule into a second skill, never open a new skill folder for one lesson).
- If the lesson supersedes an older rule, delete the older rule in the same commit.

### Step 4: Verify with one fast self-check

Run `python -m sushicore.tools check .` (target wall time under 2 seconds). If the lesson exceeds a skill's 350-word budget, either promote an older prose rule to a checker/linter or move detail tables into `references/`.

## 6. Automated self-maintenance (preventing entropy forever)

To guarantee SushiSkills never drifts back into contradictions, false-positive noise, or bloat over years of additions, Phase 8 adds ten fast, single-process meta-checks and anti-pathology guards obeying the **Tricorder Precision Contract** (tracked/staged files only, structured parsers over fragile word regexes, mandatory positive and negative test fixtures, <2% blocking false positives):

| Meta-check | What it catches automatically |
| --- | --- |
| `check_registry` | Duplicate topic owners, missing `kind` (`invariant` / `model-guardrail`), broken `anchor` headings, orphaned `conformance.md` rows, prose restating a rule owned elsewhere |
| `check_language_parity` | Any language pack missing one of the 8 conformance slots, or any new language omitted from cross-language tables |
| `check_skill_snippets` | Embedded C++, Python, Rust, TypeScript, and TOML examples in `skills/` and `sushisystems/` that fail syntax, lint, or the skill's own style rules (would have caught `PhysicsWorld` and `INTERFACE.md`) |
| `check_agnostic_fixtures` | Runs `terms.txt` regexes against positive and negative test fixtures and rejects untrimmed patterns (would have caught the `technology:` whitespace bug) |
| `check_attention_budget` | Enforces `SKILL.md` word cap (350 words), rule-count cap, total `Not when` conditional budget, negative-trigger presence, and max-skills-per-task map validation |
| `check_agent_files` | Enforces root `AGENTS.md` (80 lines / 3,500 chars), nested `AGENTS.md` (40 lines / 1,800 chars), and `CLAUDE.md` (20 lines / `@AGENTS.md`) ceilings, rejects pasted skill maps or code blocks, and verifies invariant path/symbol pointers |
| `check_duplication` | Flags newly added near-duplicate code blocks across source modules so agents reuse existing abstractions instead of copy-pasting ([Agent pathologies](AGENT_PATHOLOGIES.md)) |
| `check_test_value` (tampering guard) | Flags deleted assertions, newly added skip/disable markers, or widened tolerances on `fix` and `feat` diffs to block reward hacking ([Agent pathologies](AGENT_PATHOLOGIES.md)) |
| `check_secrets` | Scans staged and tracked files for hardcoded API keys, private keys, tokens, and credential patterns ([Design gaps and hardening](DESIGN_GAPS_AND_HARDENING.md)) |
| `check_self_conformance` | Verifies SushiSkills itself obeys `README.md`, `AGENTS.md`, `GLOSSARY.md`, `CHANGELOG.md`, `tomllib` usage, and zero stale `tools/*.py` or `<library>` leaks |

### Periodic pruning and model-upgrade cadence

At every minor release of SushiSkills and on every major frontier model upgrade, run one short pruning pass:

1. Any prose rule now enforced cleanly by a compiler, linter, or checker shrinks to a reference entry, freeing agent attention budget for newer lessons.
2. Every Tier B (`model-guardrail`) entry in `skills/registry.toml` is re-tested on the baseline harness; guardrails that current models satisfy without prompting are retired so unnecessary constraints never slow strong agents down.
3. Any dated survey or one-off measurement snapshot (such as `sushisystems-testing/references/survey.md`) moves out of live skills into the relevant design topic or version history.
4. Run the contamination, pathology, and trigger-routing benchmark (`tools/contamination/`) on any structural consolidation change and accept the change only if breaches and trigger precision/recall do not regress.
