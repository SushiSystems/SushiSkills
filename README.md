# SushiSkills

SushiSkills is the written record where Sushi Systems accumulates the engineering lessons it learns
over its lifetime so it does not repeat the same mistakes. Written as skills that any AI coding
agent or person can load, it fixes how a repository is laid out, how code is named and formatted,
how source is commented, what is logged, where documentation lives, how parallel agents stay out of
each other's files, and how commits read.

The aim is maintenance cost. A reader who knows one repository already knows the next one.

## Where things are

| Path | Holds |
| --- | --- |
| `skills/` | One folder per rule set; the table of skills is in `skills/README.md` |
| `claude/` | The owner's global instructions; see `claude/README.md` |
| `template/` | The files a new repository starts from |
| `tools/` | This repository's own checks, the script that starts a repository, and the benchmark; see `tools/README.md` |
| `sushisystems/` | The skills and settings that belong to Sushi Systems alone |
| `docs/` | The manual |

## Build

Nothing is compiled. The first command links the skills into the agents on this machine, the second
checks this repository, and the third starts a repository of your own from the skills:

```
python tools/provision/link_skills.py link
python -m sushicore.tools check .
python tools/repository/init_repository.py <target> --lang <name>
```

## Status

The last release is v0.2.1. 32 general skills and 7 of Sushi Systems are written, and a new repository can
start in Python, C++ or Rust; TypeScript and C# have their skill and no template. How much the
skills change what an agent writes is measured on small tasks only
([results](docs/design/SKILLS/MEASUREMENT.md)). Open work is in the
[backlog](docs/backlog/README.md), planned work in the [design map](docs/design/README.md).

## Documentation

The manual starts at [`docs/README.md`](docs/README.md); [installing](docs/getting_started/INSTALL.md) and
[contributing](docs/CONTRIBUTING.md) are its first pages.

## Licence

Open source under the Apache License 2.0; see `LICENSE`. Every earlier version is
under the Apache License 2.0 as well; see `NOTICE.md`.
