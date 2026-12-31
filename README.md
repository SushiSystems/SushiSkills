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
| `tools/` | The checkers every repository copies; see `tools/README.md` |
| `docs/` | The manual, starting at [`docs/README.md`](docs/README.md) |

To install the skills, read [`docs/getting_started/INSTALL.md`](docs/getting_started/INSTALL.md).

## Starting a repository

To start a repository of your own from these skills, run this in a checkout of SushiSkills:

```
python tools/repository/init_repository.py <target> --lang <name>
```

## Licence

Open source under the Apache License 2.0; see `LICENSE`. Every earlier version is
under the Apache License 2.0 as well; see `NOTICE.md`.
