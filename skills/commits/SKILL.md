---
name: commits
description: Use when writing a git commit message, a pull request title or description, or staging changes in a repository.
---

# Commits

Readers use the commit history to see what changed and why. Examples, hook detail: `references/detail.md`.

## Subject line

`type(scope): sentence` in lower case, present tense, no trailing period, a full clause under 72
characters. `type(scope)!:` marks a break of a public interface, file format or CLI; without
the `!` the MAJOR version bump is missed.

Types: `feat` new behaviour; `fix` wrong behaviour made right; `refactor` same behaviour,
different shape; `perf` fewer resources; `test` tests only; `docs` documentation only; `build`
build files, CLI, checkers, toolchain; `chore` releases (`chore(release): v0.3.2`) and
housekeeping.

- `scope` is the module or subsystem folder name. Two scopes name no folder:
  `deps`, as in `build(deps): upgrade <name> to <version>`, in its own commit, and `release`.
- A change that needs two scopes is usually two commits.
- The body is optional: paragraphs at 72 columns, the `humanizer` pass.

## One commit holds

One logical change, its tests, and its documentation (module README, design status, changelog
line). A change without them is not finished (`documentation`).

## Hooks and trailers

A commit message carries no backlog line; committing finished work does not wait on the backlog or on a test run.

- Never skip the `commit-msg` hook with `--no-verify`. It is installed once per clone, as the repository's `AGENTS.md` says.
- A commit that changes what a page describes carries the pages, or a `Docs: <page> unchanged
  (<reason>)` line at the end of the message.
- A `fix` or `feat` commit stages a test, or carries `Tests: none (<reason>)`.

## Staging

Follows `git-workflow`, section "Shared working tree".
