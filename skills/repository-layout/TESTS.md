# Test tree

Read from the `repository-layout` skill before adding a test, a test folder or a test program.

`tests/` has the same folder structure as the source: a test's path follows from the path of what
it tests, and the path of what it tests follows from the test's path. For
`include/Acme/vision/detector.hpp` the test is `tests/vision/test_detector.cpp`.
This structure is called the mirror.

## The mirror

A unit is a public header, or a source file in a language without headers. Its tests are in one file, at
the path its owner's folders give it under `tests/`. The mirror says where a test goes and never that
one must exist: the unit's promises decide that (`testing`). A unit with no promise of its own, such
as a plain data type, has no test file and needs no entry on any list.

| Repository | Unit | Test |
| --- | --- | --- |
| One module | `include/<Project>/<area>/<name>.hpp` | `tests/<area>/test_<name>.cpp` |
| Many modules | `modules/<tier>/<module>/include/<Project>/<module>/<name>.hpp` | `tests/<tier>/<module>/test_<name>.cpp` |
| Application | `applications/<app>/<path>/<name>.hpp` | `tests/applications/<app>/<path>/test_<name>.cpp` |

The table is for a language with headers. The `Testing` slot of another language's pack gives the unit, the
path and the name of its test, and where a language's own tools keep a unit test inside the file it tests,
that is its place.

A header under `include/<Project>/<tier>/<module>/` (see `references/modules-and-names.md`) mirrors to the same
`tests/<tier>/<module>/test_<name>.cpp`.

A game-engine project mirrors under the engine's own test folder; the layout skill named for the engine gives that tree.

A test file is named for what it is of: `test_<name>`, or the form the language's runner finds without
configuration, and a benchmark `benchmark_<name>`.

A unit whose tests do not fit one file, such as a facade every scenario of its module runs
through, keeps them in a folder named like its test file without the suffix:
`tests/<tier>/<module>/test_<name>/`, one `test_<aspect>.cpp` per behaviour it checks. The folder
takes the place of the unit's test file. A unit has the file or the folder, never both.

A module of any language is mirrored the same way under `tests/<tier>/<module>/`. A header
with no area, such as an umbrella at the include root (see `references/modules-and-names.md`), has its test
directly under the owner's folder: `tests/<tier>/umbrella/test_Acme.cpp` for `Acme/Acme.hpp`.

- A package's entry point is tested by `test_main`.
- A private header under `source/`, a file its language marks private and a file that only re-exports have no
  test file of their own. They are tested through the public unit that uses them, and no test includes a
  header under `source/`.
- A test that crosses modules belongs to the highest-tier module it uses, in the test file of the
  unit whose behaviour it checks. Between two modules of one tier, it belongs to the one whose
  behaviour it checks.
- A module split out of an area of a one-module repository takes its tests with it:
  `tests/<area>/` becomes `tests/<tier>/<area>/`, file names unchanged.

## What else is in the tree

| Path | Holds |
| --- | --- |
| `tests/<owner>/fixtures/<name>/` | Input data of the tests in `<name>`'s test file |
| `tests/<owner>/goldens/<name>/` | Reference outputs those tests compare against; see `testing` |
| `tests/<owner>/benchmark_<name>.cpp` | The benchmark of a unit, built into the module's benchmark program |
| `tests/<owner>/compile_<name>.cpp` | The compile-only check of a header; see `testing` |
| `tests/package/` | An out-of-tree consumer that builds against the installed package |
| `tests/support/` | The helpers the tests of several owners share, such as the fixture base, in a target only the tests link |
| `tests/<owner>/<name>.hpp` | A helper of this owner's tests, or the fake of a port this owner defines; see below |
| `tests/<owner>/README.md` | Notes the tests of one owner share, with a row per helper |

No other folder is under `tests/`: no `unit/`, `integration/`, `regression/`, `common/` or
scenario folder.

Shared test code goes to the first of these that fits:

1. The fake of a port is beside the tests of the module that defines the port, in a target any test
   may link.
2. A helper of one owner's tests is in that owner's folder.
3. A helper of several owners is in `tests/support/`, one file per responsibility.
4. Shared code with promises of its own, such as a test runner, is an internal module with its own
   tests (`INTERNAL_MODULES.md`).

A helper's name says what it does, never `test_*`, `helpers` or another name module rule 1 rules
out, and the folder's README has a row for it.

`cli/` is packaged and `tools/` is copied, so their tests stay inside them: `cli/tests/`
mirrors `cli/` by the same table, and `tools/tests/` holds the checker tests.

## Sizes are labels

A test's size is a label on the test, registered with the test framework and the build, never a
folder. Where the repository's test command can select, it runs a label or a unit, as `AGENTS.md` says. The
labels and what each allows are in `testing`.

## Programs

- Each module, and each application with tests, builds one test program, through the same build
  function, so every program is linked, labelled and placed the same way.
- The umbrella header is included by the umbrella's own test and by an example of a consumer's
  program, never by another test. A test that includes a higher-tier module's header belongs to that
  module.
- The umbrella header includes every public header, so a header that lacks one of its own
  includes still compiles when reached through it. The module's sources, compiled with the
  include roots the module declared, expose that, so a header-only module's test of each header
  includes that header first.
