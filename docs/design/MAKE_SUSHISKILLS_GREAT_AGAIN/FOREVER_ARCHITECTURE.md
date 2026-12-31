# Architecture

How the rules are divided, how a lesson enters, and what keeps the text true. The root skill and the instruction files are in [Root skill and templates](ROOT_SKILL_AND_TEMPLATES.md).

## Three layers

Each file belongs to one layer, and a layer names only the layers above it in this table.

| Layer | Where | Holds | Never holds |
| --- | --- | --- | --- |
| Doctrine | `skills/`, outside the packs | What is true in any language: design, tests, debugging, measurement, stability, formats, documents, releases, the owner's git and build policy | A product, a company tool, a build system's commands, a logger's types |
| Language and technology packs | `cpp-code-style`, `python-code-style`, `rust-code-style`, `typescript-code-style`, `unity-project-layout`, `gpu-development` | How one stack does it | A company name; a rule that contradicts the doctrine |
| Company and harness | `sushisystems/`, `claude/` | Products, commands, the logger's interface, the licence text; one harness's instructions and hooks | A copy of a rule from the other two |

No folder moves. The registry records the layer of each skill in its `[skills]` table, so the layers cost no renamed path and no broken link.

## The eight language slots

A pack answers the same eight questions, each under its own heading in `references/slots.md`. A new language fills the eight; no other skill changes.

| Slot | Question |
| --- | --- |
| `Layout` | Where do sources, tests and the package file go, as the language's own tools expect? |
| `Style` | Which formatter and linter decide, and how are things named? |
| `Comments` | What does a documentation comment look like, and on which names? |
| `Public surface` | What is public, and how is it deprecated? |
| `Version source` | Which file holds the version? |
| `Paths and exports` | Which type is a path, and how does a library export a name? |
| `Testing` | Where do unit and integration tests go, and how is a size marked? |
| `Logging` | How is a logger taken and called? |

The generic skill states the rule and names the slot by its role, "the `Testing` slot of the language's pack", without a link: the doctrine stands above the packs, and a new repository receives only the packs of its languages. It lists no languages, so it cannot omit one. `gpu-development` is about a technology and has no slots.

## The registry

`tools/skills/registry.toml` has one entry per subject. It lies beside its checker, because a file under `skills/` may not name a company skill:

```toml
format_version = 1

[skills]
testing = "doctrine"
cpp-code-style = "pack"
sushisystems-testing = "company"

[subjects.test-placement]
owner = "skills/repository-layout/TESTS.md"
anchor = "The mirror"
kind = "invariant"
enforced_by = "C17"

[subjects.minimal-diff]
owner = "skills/sushiskills/SKILL.md"
anchor = "Work"
kind = "model-aid"
added = 2026-12-31
because = "Agents edited 2.33 times the lines of the human patch, 1.09 outside tests (arXiv 2611.34875)."
```

- A subject has one owner. Another file links the owner.
- `kind` is `invariant`, true for people and any agent, or `model-aid`, which makes up for what present models do. An aid carries `added` and `because`, and is tested again when the models change.
- `enforced_by` names a conformance row, or is left out where only a reader can tell.
- The checker holds what a tool can: the owner exists, the heading exists, every skill has a layer, every conformance row has a subject. Whether two pages say the same thing in other words is found by a reader, as `docs/CONTRIBUTING.md` says.

## How a lesson enters

First ask what failed, since three of the four answers add no rule.

| What happened | What to do |
| --- | --- |
| The skill existed and was not loaded | Correct its description; add the query that missed it to the trigger set |
| It was loaded and ignored | Make it a check, or make it shorter |
| The rule was wrong or stale | Correct or delete it |
| No rule covered it | Add one, as below |

1. **Write five lines:** what went wrong, the cause, the rule in one testable sentence, where it holds, and an example that looks right and is wrong.
2. **Take the first step of the ladder that works.** A compiler or linter setting needs no text in a skill. A checker rule needs one line. Prose is for what no tool can judge.
3. **Put it in the owner** the registry names, and delete what it replaces in the same commit.
4. **Run the check command.**

`skills/sushiskills/references/lesson-intake.md` holds this for the agent.

## What keeps it true

| Check | Holds | Where it runs |
| --- | --- | --- |
| `check_registry` | Owners, anchors, kinds, layers and conformance rows | This repository |
| `check_language_slots` | Each of the five language packs has the eight headings, none empty | This repository |
| `check_skill_snippets` | Python, TOML and JSON examples parse. Other languages need a compiler and are read by a person | This repository |
| `check_reminder` | The reminder the hooks print is the text of the skills | This repository |
| `check_skill_budget` | 500 words for the root skill, 800 for the others, 1,024 characters for a description | This repository |
| `check_agent_files` | Size, reasons and pasted text of `AGENTS.md` and `CLAUDE.md` | Every repository |
| `check_secrets` | Private keys and tokens with an issuer's prefix | Every repository |
| Tampering rules of `check_test_value` | Removed assertions and new skips in a `fix` or `feat` | Every repository, printed |
| `check_duplication` | Clones of 100 tokens or more in changed files | Every repository, printed |

A check that fails a run has no known false positive. One that can be wrong prints and exits 0. A rule of a shared check has one case it must flag and one it must not, in the tests of sushicore or of `template/`. This repository holds no tests of its own rules, by the owner's ruling of 2026-12-05, so its five checks stay small enough to read, and each rule was shown a case it must flag when it was written.

No check runs while an agent works, by the owner's ruling of 2026-12-28. The commit that adds a check states the time it adds to the check command.

Two checks of the first draft are not built. A fixture check for `terms.txt` belongs to `check_agnostic`, which refuses a pattern that cannot match. A "self conformance" check would have been a collection of facts that the documentation checkers already hold.

## Pruning

At a minor release: a rule a tool now holds becomes one line; each `model-aid` is run against the benchmark without its text when the owner allows the run, and removed when nothing gets worse; a dated survey moves out of the skills. When the owner moves to a new generation of models, the aids are tested again first.
