---
name: sushisystems-dependencies
description: Use in a Sushi Systems repository together with the dependencies or api-stability skill, when pinning, finding, fetching or upgrading a Sushi library, or shipping the shared logger's runtime file.
---

# Dependencies at Sushi Systems

The `dependencies` skill names roles; this page names the tool or file for each role at Sushi
Systems. Read `references/roles-and-commands.md` for
the role table, the `hub` command table and the workspace takeover.

## The roles

- Dependency tool: `hub install`, manifest with an exact version.
- Declaration: `cli/sushistack.deps.toml`. Each linked Sushi library is in `[module] depends_on`
  and pinned in `[sushisystems.<name>]` with `version` (release tag) and `commit` (full hash).
- Path variable `<NAME>_DIR`, set by the person or the CLI; sibling checkout `../<name>`.
- `<cli> setup` clones the pinned tag under `sources/<name>/<version>/` and refuses a commit that
  differs from the pin.
- Workspace tool SushiHub; own libraries are Apache License 2.0.

## Changing a pin

The repositories that pin a library change their pin in tier order, one commit each
(`api-stability`); the library's CI builds and tests each of them before a release. `hub pins [--latest]` lists pins and exits 1
when one dependency is pinned at two versions, and it must exit 0, with no dependency pinned at
two versions, before a release is proposed. `hub bump
<name> <tag>` changes the pin in each repository in dependency order, lowest tier first, and commits
nothing. It runs no check: run `python -m sushicore.tools check .` in each repository it changed before
you commit there. `hub pin <name> <version>` changes one pin without checks.

## Workspace checkouts take precedence

`hub link` registers an existing checkout in the workspace and `hub add` clones one; the search
finds the workspace sibling first. `hub status` lists unused fetched copies; `hub clean` removes them.

## The logger's runtime file

SushiLog's `sushilog.dll` is staged once per output directory and listed in `NOTICE.md`. Its binary-interface check is "ABI version" in `INTERFACE.md` of
`sushisystems-logging`.

## The manual

Every capability the CLI or `hub` has is in the repository's manual: a guide page says what it
does and how to run it, and the FAQ links it.
