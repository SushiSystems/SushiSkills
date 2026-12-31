# Python: the eight slots

What the doctrine leaves to the language. Read the slot your step touches; the rules of the code
itself are in `../SKILL.md`.

## Layout

**One module:**

```
pyproject.toml            the package definition (a CLI keeps its own under cli/)
source/<package>/
    __init__.py           re-exports the public surface, nothing else
    <area>/<name>.py
    py.typed
tests/<area>/test_<name>.py
```

**More than one module:**

```
modules/<tier>/<module>/
    README.md
    pyproject.toml
    source/<package>_<module>/
        __init__.py
        <name>.py
tests/<tier>/<module>/test_<name>.py
```

## Style

The formatter and the linter the repository names in `pyproject.toml` decide, `ruff` where nothing was
chosen; the check command runs both. Two blank lines stand between top-level definitions and one
between methods. Built-in generics read `list[str]` and `X | None`.

| Kind | Example |
| --- | --- |
| Package, module, file | `physics_world.py` |
| Class, exception | `PhysicsWorld`, `AssetUnreadableError` |
| Enum member | `BuildType.RELWITHDEBINFO` |
| Function, method | `add_body`, `read_wave_file` |
| Variable, parameter | `sample_rate` |
| Private attribute or helper | `_pending_bodies` |
| Module constant, the logger too | `K_BLOCK_CEILING`, `K_LOGGER` |
| Bool query | `is_empty`, `has_status` |

## Comments

A module docstring after the licence lines, and Google-style docstrings, as `source-comments` writes
them. Public modules, classes, functions and methods carry one; a private helper carries one when its
name leaves something unsaid.

## Public surface

What `__init__.py` re-exports and lists in `__all__`. A deprecated name warns with
`warnings.warn("use <replacement>", DeprecationWarning, stacklevel=2)`, so the message points at the
caller.

## Version source

`version` in `pyproject.toml`. Code that prints it reads `importlib.metadata.version("<package>")`.

## Paths and exports

A path is `pathlib.Path`, and text files are opened with `encoding="utf-8"` and, when written for a
repository, `newline="\n"`. Python exports no symbols.

## Testing

`pytest`. A package's `__main__.py` is tested in `test_main.py`; `__init__.py` and a file whose name
starts with `_` have no test file. A promise of `<area>/<name>.py` is tested in `tests/<area>/test_<name>.py`, in a class that
carries the size: `@pytest.mark.small`, `medium` or `large`, or `pytestmark` for a whole file. The size
sets the timeout through `conftest.py` and `pytest-timeout`, and a test with no size fails collection.
The function's name states the promise: `test_step_rejects_a_negative_time`. Rows are
`pytest.mark.parametrize`.

A checker under `tools/` uses the standard library only, so it runs with nothing installed. Its tests are
in `tools/tests/`, written with `unittest`, with `K_TEST_SIZE = "small"` at file level or on the class,
which overrides the file's; pytest runs them too. Tests run in parallel workers. A `small` test takes no
`tmp_path` and starts no subprocess.

## Logging

Standard `logging`, one logger per module, with the arguments passed apart from the message:

```python
K_LOGGER = logging.getLogger("project.assets")

K_LOGGER.warning(
    "asset %s rejected: %d bytes over the %d byte limit",
    asset_id,
    size - K_MAX_BYTES,
    K_MAX_BYTES,
)
```

A disabled level skips the formatting and still evaluates the arguments, so a costly one stands behind
`K_LOGGER.isEnabledFor(logging.DEBUG)`. An f-string is formatted every time. `TRACE` is registered as
level 5, and `FATAL` is `CRITICAL`. A library adds no handler: the entry point sets the handlers and the
levels, reading `<PREFIX>_LOG_LEVEL`, and its formatter replaces line breaks and control characters, which
the standard one lets through. The output of a command goes to stdout from the command layer.
