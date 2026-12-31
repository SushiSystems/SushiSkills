---
name: continuous-integration
description: Use when adding or changing a CI workflow, when CI fails, or before proposing a release, in a repository.
---

# Continuous Integration

CI runs the local checks on every supported platform. Why: `references/rationale.md`.

## Stages

This skill owns what runs when; `references/stages.md` has every stage, and is read before a job
changes. No `quarantined` test gates.

- Pre-merge (pull request): the check command of `project-tools`, builds, `small` and `medium` tests of
  changed modules and those above, shuffled with a printed seed, also under ASan and UBSan; fuzz
  corpora; the coverage of the diff, printed. 20 min median, 45 max.
- Post-merge (push to `main`): every module plus TSan, 60 min. Nightly adds fuzzing, full
  coverage, benchmarks and quarantined tests, 3 hours. A release tag adds packaging.
- A sanitizer job gates, never allowed to fail; no MemorySanitizer; coverage never gates. A
  game engine's edit-time and play-time tests are two jobs. Mutation testing only when the owner asks.
- `large` tests run on no runner. The owner starts them through the CLI before a release, and the
  proposal shows the output.
- A repository pinning an upstream builds on the tag before merge, upstream `main` after.

## Workflow rules

1. Full-history checkout.
2. CI calls only the project CLI, save where `sushiskills` default 2 allows.
3. Three workflows: `ci.yml` (pre-merge on a pull request, post-merge on a push to `main`),
   `nightly.yml`, `release.yml`.
4. `gate` depends on every pre-merge job and is the one check that decides. Work reaches
   `main` as `git-workflow` says.
5. Every job has a timeout; a newer push cancels the older run.
6. Caches key on compiler, flags and build files; dependency caches on the manifest.
7. A job prints its CLI command first.
8. Third-party actions are pinned by commit hash.

## Pushes that need no run

The `push` trigger lists prose under `paths-ignore` (`docs/**`, `**/*.md`), which judges every file
of the push; the check command has passed locally before it. No commit carries `[skip ci]`: one such
message can skip the run of code pushed beside it.
**Not when:** the trigger is `pull_request`, whose `gate` would stay pending, or prose is the
repository's product, as in a collection of skills.

## When CI fails

- Read the first failed log as its job ends; fix per `sushiskills` default 3.
- A failing `main` is fixed at once. When the first fix fails, propose the revert. The owner pushes
  either one. Nothing else is merged into it, and no release is cut, until CI passes.
- Reproduce a CI-only failure locally; an environment fault goes to `backlog`, step 4.
- Never disable a job or allow it to fail so that CI reports success.
