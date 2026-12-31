---
name: project-tools
description: Use when adding a repository's tools/ folder, writing or changing a checker, running a manual audit of comments, layering, documentation layout or changelog, or before reporting work as finished, in a repository.
---

# Project Tools

A repository has one check command, named in its `AGENTS.md`. It runs the checkers and the checkers'
own tests; it never builds, runs the project's tests or rewrites the tree it checks, and it prints only
failures. A repository adds checkers; it never drops one to make a change pass.

- The roles the tooling fills are listed in [conformance](references/conformance.md). An
  implementation of this standard fills every row that applies and tests itself against the list.
- A checker prints `path:line: rule_name: message` and exits 1 on a finding. Only a rule with no known
  false positive fails; a rule that can be wrong prints its finding and exits 0. When a failing rule
  turns out wrong once, it is corrected with a test of that case, or it stops failing.
- One `rule_<what>` function and one table row per rule; settings only as named constants or in
  one settings file; no side effects. A checker never reads a git-ignored file.
- A checker has tests. Python checkers use the standard library only.
- Shared checkers that come from a package are changed there; none is copied into `tools/`.
- Install the `commit-msg` hook once per clone; it is never skipped. The checkers run through the
  check command and CI.
- A list of known findings only shrinks, and each of its lines names an open backlog entry. A
  failing test is never listed.
- Run the check command before reporting finished and before every commit. A claim that it passed
  carries the command and its pasted output.
- A check no tool does is a review item, and the report says it was not machine checked.
- Dropping a backlog entry whose work is not done, and setting a design document to `Withdrawn` or
  `Superseded`, are the owner's decisions.
