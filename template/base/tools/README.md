# tools

Python 3.11 or newer, standard library only. Run from the repository root.

| Command | Does |
| --- | --- |
| `python -m tools check` | Backlog table, changelog, skill front matter, links, then every step of `steps.toml` |
| `python -m tools test` | The steps marked `test = true` |
| `git config core.hooksPath tools/hooks` | Installs the hooks, once per clone |

`steps.toml` and this file belong to this repository. A step is `name`, `command`, `requires` (a path whose
absence skips it) and optionally `test = true`. The other files come from SushiSkills; `init_manifest.json` records them, and they are updated
from there, not edited here.
