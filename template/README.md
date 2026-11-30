# template

What `tools/repository/init_repository.py` copies into a new repository.

| Folder | Copied | Owned afterwards by |
| --- | --- | --- |
| `base/` | Always | The project, except `tools/` code, which `--update` replaces and refuses when edited; `tools/README.md` and `tools/steps.toml` stay the project's |
| `languages/<name>/` | With `--lang <name>`, with the skill `<name>-code-style` | The project |
| `ci/` | With `--ci` | The project |

A new language is a new folder here (`steps.toml`, `gitignore`, `ci-install.yml`) and its
code-style skill. No script changes.
