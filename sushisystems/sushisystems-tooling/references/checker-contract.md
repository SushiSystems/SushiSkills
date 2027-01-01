# Project tools: the set, sharing, hooks and schedule

Detail for the rules of the `project-tools` skill; read this
when setting up or running the tools.

## The set

The set ships in the shared tooling library's package, under these areas:

- `documentation/`: `check_source_comments.py`, `check_docs_layout.py`, `check_benchmark_page.py`,
  `check_changelog.py`, `check_backlog.py`, `check_design_format.py`, `check_design_topics.py`,
  `check_module_install.py`, `check_docs_truth.py`, `check_docs_facts.py`, `check_docs_follow.py`,
  `check_agent_files.py`
- `layering/`: `check_layering.py`, `check_agnostic.py`, `check_umbrella.py`,
  `check_module_graph.py`
- `testing/`: `check_test_mirror.py`, `check_test_sizes.py`, `check_test_value.py`,
  `check_test_odr.py`, `check_probes.py`
- `naming/check_acronyms.py`, which holds declared names to one spelling per acronym,
- `logs/check_logging.py`, `ci/check_workflows.py`, `checking/check_sushicore_pin.py`,
  `unlinked/check_unlinked.py`, which names files nothing references, `security/check_secrets.py`, and
  `duplication/check_duplication.py`, which prints and never fails

Read `checkers.md` for what each checker enforces and which skill holds the rule.

The library's check command runs the set and the checker tests, in the order listed above.
`licensing/write_license_block.py` is run when a repository is created, when its licence changes, and with
`--report` to prove the blocks are in place.

## Contract details

- Entry: a shared checker runs as a module of the library package, `[paths...]`; a repository's
  own one as `python tools/<area>/check_<what>.py [paths...]`.
- Configuration has three exceptions to the `K_` constants and `tools/settings.py` rule:
  `docs/.docs_truth_allow` for `check_docs_truth.py`, the known-findings baseline for
  the check command and `tools/accepted_findings.toml` for `check_module_graph.py`.

## Shared and own tools

The shared checkers live only in the library package and run at the release the repository
requires; a fix reaches every repository with that release, and no file under `tools/` copies one.
A repository's `tools/` holds what differs between repositories: `settings.py`, `README.md`, which
lists its own tools, `known_findings.toml`, the hooks, and its own checkers at any path.

## Hooks

The library's `install-hooks` command points git at the tracked `tools/hooks/`, which holds
`commit-msg`. It runs the library's commit-message hook, which enforces the subject grammar of
`commits`, the pages that follow the changed files and the tests trailer. It then lists the backlog
entries and design topics an accepted commit left as they were, and what a `fix` or a `feat` took from
the tests, and does not refuse for them. The checkers run through
`python -m sushicore.tools check .` and CI. A rule whose result changes with the date, the backlog's
age limit and the grace of closed work, reports and fails nothing.

## Known findings

The file `known_findings.toml` is beside `settings.py`; only the repository changes it. Read
`checkers.md` for what fails and how the list is written.

## When to run

| Moment | Run |
| --- | --- |
| On request | Every checker with `--report`; its list of closed work is what the owner may have deleted |
| Before a backlog migration, and on request | The backlog fact check, `fact-check.md` |

## Sushi checker options and moments

- Every checker takes `--report`, which counts and exits 0, and `--rule NAME`.
- Before a commit touching `docs/`: `check_docs_layout`, `check_changelog`, `check_docs_truth`.
- After a public name, header path or CLI command changes: `check_docs_truth`.
