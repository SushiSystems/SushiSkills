---
name: sushisystems-tooling
description: Use in a Sushi Systems repository together with the backlog, design, project-tools, build-throughput or versioning-and-release skill, to know that sushicore provides the tool for each tooling role, how its backlog and design commands run with and without a module CLI, what tools/settings.py sets, and the CLAUDE.md block every repository carries.
---

# Tooling at Sushi Systems

The doctrine's tooling skills name roles; this page says which tool serves each role at Sushi Systems.

- Shared tooling library: `sushicore`, on Python 3.11 or later; its one runtime dependency is `rich`, and `typer` is optional. The
  checkers under `tools/` use the standard library only
  (`tomllib`, never `tomli`).
- Backlog and design tools: `sushicore`'s commands, `<cli> backlog ...` and `<cli> design ...`
  in a repository with a module CLI, `python -m sushicore.backlog ...` (design the same way) in
  one without (a web application run by `npm`). References:
  sushicore's `docs/reference/BACKLOG.md` and `DESIGN.md`.
- Build tools: from sushicore (`build_tree`, `build_admission`, `build_gate`, `build_report`).
- Module manifest: `sushi-module.toml`.
- Shared checkers: the `sushicore.tools` package, at the release the CLI requires. Run with
  `python -m sushicore.tools check .`; hooks with `python -m sushicore.tools install-hooks .`.
  A shared checker module runs as `python -m sushicore.tools.<area>.<checker>`.
- Documentation host: `docs.sushisystems.io`, named by `docs/publish.toml`.

`tools/settings.py` sets the constants in `references/settings.md`; the ones every repository
shares live once in `shared_settings.py` beside this file, which the settings run (`apply_settings.py`) copies from. A repository's `AGENTS.md` carries the block in `CLAUDE_TEMPLATE.md`, between
`<!-- agent-block:begin -->` and `<!-- agent-block:end -->`, and the settings run rewrites it each
time; `CLAUDE.md` holds the line `@AGENTS.md` and the repository's own lines, never a section of
the block. A repository's
setup command runs `python -m sushicore.tools install-hooks .`.

## What this layer adds to the doctrine skills

The doctrine says "as `AGENTS.md` says" for the backlog, the design and the checks. At Sushi
Systems these pages say how. Read the one your task touches.

| Page | Adds |
| --- | --- |
| `references/backlog-commands.md` | The backlog commands and the work-or-issue choice |
| `references/backlog-store.md` | The store under `docs/backlog/`, its columns, states and areas |
| `references/design-commands.md` | The design commands |
| `references/documentation-tools.md` | Generated views, fact markers, archive and documentation checkers |
| `references/checkers.md` | The SushiCore command for each conformance row |
| `references/checker-contract.md` | The checker contract, hooks and known findings |
| `references/fact-check.md` | The backlog fact check |
| `references/cmake-build.md` | Shared `SushiBuild` CMake modules, SYCL toolchain gotchas, `build_gate` and `ccache` |
