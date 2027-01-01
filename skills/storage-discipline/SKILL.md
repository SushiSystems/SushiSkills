---
name: storage-discipline
description: Use when about to write files outside the repository's source tree, in a scratchpad or temp directory, to capture command output, copy or back up files, compile a scratch binary, build a project or inspect its build directories, install a package, download data, or before reporting a session finished, in a repository.
---

# Storage discipline

A session deletes every scratch file it created before it ends and manages disk space for every
buildable project it works in. Why: `references/detail.md`.

## No worktrees, no second build trees

- Never open a git worktree, for yourself or a subagent (`isolation: "worktree"` included).
- Never configure a build tree beyond the one the repository keeps for each configuration; a baseline
  or bisect runs in one of them, or ask.

## Build space

For every buildable project, disk space inside the repository's build directories and build caches
is the agent's responsibility across sessions.

- Whenever a session runs a build, measure each build directory the project holds (and its largest
  subtrees: dependency outputs, incremental caches, cross-target outputs, compiler caches) with one
  command before reporting finished, and state the total size in the report.
- Keep growth inside the repository's cap. Without one, investigate and report any development
  build directory over 10 GB, or growth over 2 GB from a single task.
- Reclaim stale, regenerable build artifacts inside the build directory (orphaned hash folders,
  expired incremental caches, unused cross-target outputs, compiler-cache entries past the cap)
  when no process runs from that tree. Sweep without waiting for the owner, and keep live warm
  outputs when targeted sweeping works.
- Deleting an entire active configuration tree, or any file outside the build directory (source,
  data, local databases, model weights, SDKs, toolchains, global caches), waits for the owner with
  its size and purpose.
- Never sweep a build directory while a build, test runner, or application runs from it.
- When a build directory accumulates duplicate hashes or grows unexpectedly, find which flags,
  feature sets, profiles, or target triples caused the churn and report the cause (or file a
  backlog entry) instead of relying on cleanup alone.

## Scratch

- Scratch goes in the harness's scratchpad only, never `/tmp`, `%TEMP%` root, the home directory
  or the repository root.
- A scratchpad stays under 20 MB; no file is over 1 MB.
- Never in scratch: build output; copies of the repository, a module, a dependency or a build
  directory; virtual environments, models, datasets, archives, installers, downloads; backups of
  git-held files.
- Build through the CLI into the owner's build directory. A binary only to test an idea is not
  built: read the code, or ask.

## Capturing output

- Bound every capture at the source (`| tail -n 200`, `| head -n 200`, `| grep`); never redirect
  a whole build or test log to a file. No capture exceeds 1 MB.
- Bound a background command the same; start none with unpredictable output.

## Files the task does not name

- Create no note, summary, report, backup or `_v2` copy; one file per purpose, overwritten.
  Findings go in the reply, the backlog or a design topic. The one plan is `PLAN.md`, in
  scratch while the work is open.
- Run Python with `PYTHONDONTWRITEBYTECODE=1` and pytest with `-p no:cacheprovider`; leave no
  `__pycache__`, `.pytest_cache` or other tool cache in a tree.

## Before anything large

A download of any size waits for the owner. Ask first, with size and purpose, before anything that
writes over 1 GB, leaves over 200 MB (model, dataset, full copy, global install) or copies, moves
or extracts over 1 GB, temporary or not. Install no package for one command; use existing
environments; add no cache, virtual or conda environment unasked.

## Cleaning up

- Delete what you created once done with it. Outside stale regenerable artifacts under Build
  space, never delete what you did not create.
- Before reporting finished, delete every file you created in scratch. Where you wrote any, measure
  that one folder with one command and state its size.
- List old session folders and caches outside the repository's build directories, with sizes;
  deleting them waits.
