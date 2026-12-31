# template

What `tools/repository/init_repository.py` copies into a new repository.

| Folder | Copied | Owned afterwards by |
| --- | --- | --- |
| `base/` | Always | The project, except `tools/` code, which `--update` replaces and refuses when edited; `tools/README.md` and `tools/steps.toml` stay the project's |
| `languages/<name>/` | With `--lang <name>`, with the skill `<name>-code-style` | The project |
| `ci/` | With `--ci` | The project |
| `module/` | By hand, into a module with a command or a trap of its own | The project |

`base/AGENTS.md` names the language skills in its `Packs:` line, which init fills in. `--update` adds no
language and no workflow: their files are the project's, so they are copied by hand.

A new language is a new folder here (`steps.toml`, `gitignore`, `ci-install.yml`) and its
code-style skill. No script changes. Two parts are optional: `skills`, one skill name per line that
the language brings beside its code-style skill, and `files/`, copied into the repository as it
stands.

Each test step writes a JUnit report, named by `junit` in `steps.toml`, and the check holds its times to
the budgets. Each language's `files/` gives its tests the timeout of their size (the `testing` skill): Python a
`conftest.py` for `pytest-timeout` that fails collection for an unsized test, Rust a
`.config/nextest.toml` that reads the size from the test name's `small_`, `medium_` or `large_`.
C++ copies `tests/support/tolerance.hpp`, which derives the tolerance of a floating-point
comparison from the rounding bound of the operation (conformance row C18), so no C++ test types an
epsilon; it brings `build-throughput` and `performance`, which `cpp-code-style` names.
