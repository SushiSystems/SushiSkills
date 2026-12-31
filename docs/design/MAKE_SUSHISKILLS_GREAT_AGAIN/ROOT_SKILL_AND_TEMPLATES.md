# Root skill and AGENTS/CLAUDE templates

Engineering specification for two core surfaces of the rebuilt SushiSkills system: the ground-up rewrite of `skills/sushiskills/SKILL.md` (Phase 6) and the governed `AGENTS.md` and `CLAUDE.md` templates shipped by SushiSkills (Phase 7).

## 1. Ground-up design of `skills/sushiskills/SKILL.md`

### Purpose

An agent reading `skills/sushiskills/SKILL.md` at session start must finish in under one minute with two clear mental models:

1. **What engineering work is, in abstract form:** framing intent and constraints before touching files, respecting module and data boundaries, implementing cleanly in the stack's native idiom, verifying objectively with tests and checks, leaving code, docs, and tracking state truthful, and turning new failure modes into permanent guards.
2. **How an engineer operates inside this organization (Sushi Systems when paired with `sushisystems-specific`):** minimizing lifetime maintenance cost, holding strict authority boundaries with the owner, trusting skills over accidental legacy code, acting immediately on reversible local steps, and loading only the 2 to 3 skills the current task needs.

### Design constraints from literature

- **Assume high base intelligence (Agent Skills spec, `agentskills.io`):** spend zero lines teaching basic programming concepts or listing obvious advice. Spend every word on organizational invariants, authority boundaries, and failure modes models do not infer on their own.
- **Three-tier progressive disclosure (`agentskills.io`; Anthropic Context Engineering 2025):** keep `SKILL.md` under **350 words** (~450 tokens). Keep all references strictly **one level deep** (`references/skill-map.md`, `references/solid.md`, `references/excuses.md`, `references/lesson-intake.md`, `references/no-cli.md`).
- **5 to 9 killer rules, front-loaded (Gawande; Liu et al. 2024; IFScale 2025):** place the core authority rules and engineering boundaries first (primacy zone), eliminate redundant overlaps between Boundaries and Defaults, and keep conditional branches minimal.
- **Agnostic layer integrity:** `skills/sushiskills/SKILL.md` encodes the exact Sushi Systems engineering culture in company-neutral terms so `check_agnostic` passes, while `AGENTS.md` pairs it with `sushisystems-specific` for company products, tools, licence blocks, and commands.

### Target section structure of `skills/sushiskills/SKILL.md`

1. **YAML frontmatter:** third-person trigger description naming both what the skill establishes and when every session loads it (~40 words).
2. **Mission (2 lines):** states why the discipline exists: SushiSkills is the living written record of engineering lessons accumulated to prevent repeated mistakes and minimize lifetime maintenance cost.
3. **What engineering work is (6-step abstract loop, 6 short bullets):**
   - **Understand intent and verify premises:** read the task, the owning design topic, and open backlog entries on touched paths; test any diagnosis or hypothesis against live code and execution before acting.
   - **Search before creating and respect seams:** grep existing modules before introducing new helpers or dependencies; keep narrow abstractions at I/O and module boundaries and contiguous non-virtual layout on hot loops.
   - **Make the minimal idiomatic change:** write clean code in the repository's language pack, touching only the lines required for the task's acceptance criterion; no speculative abstractions, no drive-by refactors, no silent fallbacks, no copying broken legacy patterns.
   - **Read before citing and verify with fresh evidence:** inspect every symbol, flag, path, and dependency before referencing it; run checks, tests, or measurements after the final edit in the current tree; never weaken or tamper with tests to make a run pass.
   - **Synchronize truth without doc bloat:** update only the tests, module docs, design status, and changelog affected by the change; create no unrequested summary files or redundant comments.
   - **Capture lessons:** when work uncovers a new failure mode, automate a guard first (compiler, linter, checker) and add prose only where no tool can verify it.
4. **Order of authority (4-level hierarchy, 1 short block):**
   1. Written owner ruling in the repository.
   2. Task requirements and owning design topic intent.
   3. Active skills (`sushiskills` + task skills + declared company layer).
   4. Existing code (proves current behavior, interfaces, and callers; never approves form).
5. **Engineering boundaries (6 non-overlapping rules, zero duplication with Defaults):**
   1. **Minimal, grounded, seam-respecting changes:** change only what the task needs (no speculative wrappers, no drive-by edits outside touched lines, no copy-pasting code that exists in another module); read every symbol, path, and package before citing it; keep narrow abstractions at I/O and module seams and contiguous non-virtual layout on hot loops (`references/solid.md`).
   2. **Honest, fresh verification and test integrity:** state what ran after the final edit in the current tree, with exact command, scope, and raw output; passing by accident is unfinished; never weaken, skip, delete, or stub tests to pass; report pre-existing defects seen in touched files once without silently rewriting unrelated functions.
   3. **Fail loud and verify premises:** never hide errors with silent default returns or broad catch blocks; treat user hypotheses and issue descriptions as leads to verify against code and execution, stopping and showing contradicting evidence whenever a premise fails.
   4. **Maintainability before premature optimization:** structure hot paths cleanly at design time; measure before and after every later optimization.
   5. **Owner authority:** the owner decides module boundaries, public interfaces, data ownership, external dependencies, new modules/packages, deletions of pre-existing assets, pushes, and releases. The engineer owns internal structure, naming, test shape, work order, and local reversible edits inside the task. Never guess to avoid asking.
   6. **Skills over legacy precedent:** where existing code disagrees with a skill, new work follows the skill; do not convert untouched files outside the task.
6. **Working rhythm (3 defaults with clean `Not when` lines):**
   1. **Act on known local reversible steps now** and verify immediately; wait only on owner decisions or irreversible actions, asking in one line with a recommendation. *Not when:* the step crosses an owner boundary or cannot be undone.
   2. **Run through the repository's CLI or scripts** so runtime search paths and policies hold. *Not when:* a debugger runs one target inside that environment, or the repository has no CLI (`references/no-cli.md`).
   3. **Load 2 to 3 skills per task** from `references/skill-map.md`, plus the company layer declared in `AGENTS.md`. *Not when:* a task crosses domains that explicitly require a fourth pack.
7. **One-level reference index:** compact 5-row table pointing directly to `references/skill-map.md`, `references/solid.md`, `references/excuses.md`, `references/lesson-intake.md`, and `references/no-cli.md`.

### Target draft outline (approximate budget: ~320 words)

The exact wording is authored and verified in Phase 6 against `check_skill_budget`, `check_agnostic`, and `tools/contamination/` so that shorter text does not regress adherence on smaller models.

## 2. `AGENTS.md` and `CLAUDE.md` templates inside SushiSkills

### Literature basis

- **ETH Zurich / LogicStar.ai (2026, arXiv:2602.11988):** verbose or auto-generated `AGENTS.md` files decreased task success and raised inference cost by over 20%. Context files must follow a strict **minimal-context strategy** holding only non-inferable essentials.
- **Monotonic bloat ("catastrophic remembering", +226% lifetime growth):** teams keep appending one-off fixes to `CLAUDE.md` and `AGENTS.md` because adding feels cheap and deleting feels risky, causing instruction dilution and stale-rule overrides.
- **Anthropic & HumanLayer `CLAUDE.md` guidance:** stay well below 200 lines (target under 80 lines for root), rely on linters instead of prompt rules, use file pointers instead of copied code or tables, and use directory nesting or path-scoped rules for local nuance.
- **Agentic AI Foundation (Linux Foundation) `AGENTS.md` open standard:** designate `AGENTS.md` as the single cross-harness source of truth; nest optional `<module>/AGENTS.md` files using nearest-file-wins scoping; point tool-specific files (`CLAUDE.md`) to `@AGENTS.md`.

### Template location and ownership

All repository agent templates live under `templates/agents/` inside SushiSkills (replacing the current split between `sushisystems/sushisystems-tooling/CLAUDE_TEMPLATE.md` and `template/base/`):

| Template file | Installed to | Purpose | Hard budget |
| --- | --- | --- | --- |
| `templates/agents/AGENTS.root.md` | `<repo>/AGENTS.md` | Single cross-harness source of truth for identity, commands, top-level map, skill pointer, and non-inferable repo traps | **80 lines / 3,500 chars** |
| `templates/agents/AGENTS.module.md` | `<repo>/modules/<tier>/<mod>/AGENTS.md` (optional) | Local commands, module traps, and design topic pointer for complex modules only | **40 lines / 1,800 chars** |
| `templates/agents/CLAUDE.md` | `<repo>/CLAUDE.md` | Thin Claude Code adapter pointing to `@AGENTS.md` (plus at most Claude-only harness overrides if ever needed) | **20 lines (1 line default)** |

### Eliminating copied 35-row skill maps from every repository

Today `sushisystems/sushisystems-tooling/skill_map.py` injects a 35-row skill table (~50 lines) into every Sushi repository's `AGENTS.md`. That duplicates `skills/sushiskills/references/skill-map.md` across 20 repositories and consumes over half of the optimal root budget with irrelevant rows (such as Unity or Rust rows inside a pure Python repo).

Under the new template:

- Root `AGENTS.md` declares only `Standard: sushiskills`, `Company layer: <name|none>`, and **the 1 to 2 language/tech packs this repository actually uses** (for example `Packs: cpp, gpu-development`), plus a one-line pointer to `sushiskills` and `references/skill-map.md`.
- Every repository saves ~45 lines of startup context on every turn and stops going stale whenever an unrelated skill changes.

### Root `AGENTS.md` template shape

```markdown
# Agent instructions

Standard: sushiskills
Company layer: <company-layer-or-none>
Packs: <repo-language-and-tech-packs>

<One sentence stating what this repository does and who uses it.>

## Commands

| Task | Command |
| --- | --- |
| Check | `<check-cmd>` |
| Build | `<build-cmd>` |
| Test | `<test-cmd>` |
| Backlog | `<backlog-cmd> next|list|show|here|add|close` |
| Design | `<design-cmd> list|show|owner|check` |
| Hooks (once per clone) | `<hooks-cmd>` |

## Layout pointers

- `<path>`: <5-to-8 word role pointer; 5 to 8 rows max, no copied trees or schemas>

## Skills

Load `sushiskills` and `<company-layer>` before work, then load only the 1 to 2 task skills needed from `sushiskills` (`references/skill-map.md`) for `<repo-language-and-tech-packs>`.

## Non-inferable invariants

<!-- Only facts an agent cannot infer from code and no linter enforces. Cite the guarded path/symbol. Max 10 bullets. -->
- `<path-or-symbol>`: <concise invariant or trap>

## Scoped instructions

Subdirectories with local traps carry their own `AGENTS.md`; follow the nearest file for edits inside that folder.
```

### Nested `<module>/AGENTS.md` template shape (optional)

Created only when a module has local commands or non-inferable invariants that do not apply to the rest of the repository:

```markdown
# <Module> agent notes

Design topic: `docs/design/<TOPIC>/README.md`

## Local commands

- Test this module: `<module-test-cmd>`

## Local invariants

<!-- Max 8 bullets. Every bullet cites a real file or symbol in this module. -->
- `<file-or-symbol>`: <concise non-inferable constraint>
```

### `CLAUDE.md` template shape

```markdown
@AGENTS.md
```

No section owned by `AGENTS.md` ever appears in `CLAUDE.md`. If a repository ever needs Claude-specific conditional path rules, they live in `.claude/rules/<area>.md` with explicit YAML `paths:` globs rather than bloating root `CLAUDE.md`.

## 3. Growth and pruning governance (preventing context rot forever)

To prevent the empirically measured +226% monotonic bloat of agent instruction files, six enforceable rules govern every edit to `AGENTS.md` and `CLAUDE.md`:

### Rule 1: Hard size ceilings enforced by `check_agent_files`

| File | Max lines | Max characters | Action when exceeded |
| --- | --- | --- | --- |
| Root `AGENTS.md` | 80 | 3,500 | Checker exits 1; commit/PR cannot merge until pruned or scoped |
| Nested `<dir>/AGENTS.md` | 40 | 1,800 | Checker exits 1; promote rules to checkers or split by submodule |
| Root `CLAUDE.md` | 20 | 900 | Checker exits 1; move non-harness content to `AGENTS.md` or `.claude/rules/` |

### Rule 2: The 3-question admission gate

A new bullet may be added to `AGENTS.md` **only if all three answers are YES**:

1. **Non-inferable:** Would a competent coding agent miss this by reading the repository code and build files?
2. **Non-automatable today:** Can this not be enforced right now by a compiler flag, type check, formatter, linter, or checker?
3. **Directory-wide:** Does this apply to most tasks in this directory?
   - If it applies to one module only -> put it in `<module>/AGENTS.md` or `<module>/README.md`.
   - If it applies to every repository -> route it through the SushiSkills **Lesson Intake Pipeline** (`FOREVER_ARCHITECTURE.md`), never paste it into each repository's `AGENTS.md`.

### Rule 3: Pointers only, zero copies

`AGENTS.md` and `CLAUDE.md` never contain:

- Multi-line code snippets or API schemas (point to the source file path instead).
- Copied style rules already enforced by `.clang-format`, `rustfmt`, `clippy`, `ruff`, `eslint`, or `dprint`.
- Copied directory trees or full skill maps.
- Auto-generated `/init` repository summaries.

### Rule 4: Promotion and one-in-one-out discipline

When a root `AGENTS.md` sits above 65 lines (80% of budget), adding any new invariant requires one offsetting action in the same commit:

- **Promote** an older prose bullet to a linter/checker rule and delete the bullet, OR
- **Scope** a module-specific bullet down into `<module>/AGENTS.md`, OR
- **Delete** an obsolete bullet whose failure mode has been eliminated.

### Rule 5: Grounded anti-staleness links

Every bullet under `## Non-inferable invariants` must name a real file path or symbol in backticks. `check_docs_truth` verifies those references on every check run; if the file or symbol is deleted or renamed, CI fails immediately so stale instructions never silently survive to mislead future agents.

### Rule 6: Release pruning pass

At every minor release of a repository (and of SushiSkills), review every bullet under `## Non-inferable invariants` against recent work and current tool checks: delete bullets now enforced by tools or followed reliably by current models without prompting.
