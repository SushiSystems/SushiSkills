---
name: python-code-style
description: Use when writing, reviewing or refactoring Python in a repository - a library, a service, a command line interface, a checker under tools/ or tests - including its package layout, naming, class shape, errors, subprocesses and logging.
---

# Python Code Style

Python 3.11+, [unit rules of `sushiskills`](../sushiskills/references/solid.md); entry points
parse, delegate. Before a new package, file, test or log call: [slots](references/slots.md).

- Layout: `repository-layout`'s module-count predicate holds. Import from lower tiers, never a private
  name of another module. A CLI is a module: `commands/` parses; `services/` works, and never imports
  the command framework or prints.
- Formatting: 4 spaces, 100 columns, double quotes, trailing commas on multi-line collections
  and calls; `from __future__ import annotations` after each module docstring; built-in-generic
  annotations on every signature.
- Names: `snake_case` modules, files, functions (verb first), variables; `PascalCase` classes,
  exceptions, protocols, enums; `UPPER_SNAKE` enum members; `K_UPPER_SNAKE` constants. A name private to
  its module or class starts with `_`. A module-level constant keeps `K_` and takes no underscore, the
  logger included, and `__init__.py` leaves out the ones that are not for callers. A bool query reads as
  a question.
- Acronyms, one rule in every language: capitals in `PascalCase` and `camelCase` (`BodyID`,
  `HTTPServer`, never `BodyId`), lower case in `snake_case` and at the start of a `camelCase` name
  (`body_id`, `httpClient`). A mixed-case term keeps its spelling (`IPv4`, `IoT`).
- Files: one primary class per file, named for it, with the small functions that serve only that class;
  no `utils.py`, `helpers.py`, `common.py`.
- Class: public methods first; dependencies via `__init__`, no singletons or hidden globals;
  interfaces are stateless `typing.Protocol`, implementations separate; plain data
  `@dataclass(frozen=True, slots=True)` unless mutable; `@typing.final` unless meant for inheritance.
- Errors: each module's exceptions share one base error; raise the most specific, never bare
  `Exception` or `assert` for input; re-raise third-party errors as the module's own with
  `raise ... from error`; no `except:` or `except Exception: pass`; raise or log every failure. The
  entry point catches the base error, prints a line, exits non-zero.
- Resources: a file, lock, connection or temporary folder is opened in a `with`. A lock names what it
  guards, two are taken in one written order, and none is held across a wait or a callback. Every wait,
  join and request has a limit.
- Subprocesses: an argument list, `check=True` or a handled return code, and a `timeout`. Never
  `shell=True` on text the program did not write.
- Outside data: never `pickle`, `eval`, or a YAML loader other than the safe one. A size or a count read
  from it is checked against a limit before anything is allocated.
- Numbers: `int` has no ceiling and a file field or an array element does, so a value is range-checked
  where it leaves Python. Floats are compared with a tolerance; money is `Decimal` or whole cents.
- The package tool and `pytest` run only through the repository's CLI (`sushiskills`).
