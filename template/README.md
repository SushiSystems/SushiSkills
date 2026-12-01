# template

What `tools/repository/init_repository.py` copies into a new repository.

| Folder | Copied | Owned afterwards by |
| --- | --- | --- |
| `base/` | Always | The project, except `tools/` code, which `--update` replaces and refuses when edited; `tools/README.md` and `tools/steps.toml` stay the project's |
| `languages/<name>/` | With `--lang <name>`, with the skill `<name>-code-style` | The project |
| `ci/` | With `--ci` | The project |
| `support/cpp/` | Never; a C++ project copies `tolerance.hpp` to `tests/support/` by hand | The project |

A new language is a new folder here (`steps.toml`, `gitignore`, `ci-install.yml`) and its
code-style skill. No script changes.

`support/cpp/tolerance.hpp` derives the tolerance of a floating-point comparison from the
rounding bound of the operation (conformance row C18), so no C++ test types an epsilon. It is not
a language folder: a `cpp` language would copy `cpp-code-style`, which names `build-throughput`
and `performance`, two skills init does not copy.
