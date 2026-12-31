# Project tools: each conformance row at Sushi Systems

Read this when you need to know which SushiCore command fills a role of the standard, when you
write or change a checker, or when you set up a repository's known findings. The roles are in
`references/conformance.md` of `project-tools`; one command fills each row. `<cli>` is the
repository's module CLI, or `python -m sushicore.backlog` and `python -m sushicore.design` in one
without.

| Row | Role | At Sushi Systems |
| --- | --- | --- |
| C1 | Check command | `python -m sushicore.tools check .` |
| C2 | Hooks | `python -m sushicore.tools install-hooks .`; the commit-msg hook runs `tools.hooks.commit_msg` |
| C3 | Backlog read | `<cli> backlog list`, `show`, `next`, `here` |
| C4 | Backlog write | `<cli> backlog add`, `set`, `close` |
| C5 | Backlog check | `python -m sushicore.tools.documentation.check_backlog`, which runs `backlog check` |
| C6 | Commit subject | The commit-msg hook, `python -m sushicore.tools.hooks.commit_msg` |
| C7 | Design read | `<cli> design list`, `show`, `owner` |
| C8 | Design check | `python -m sushicore.tools.documentation.check_design_format` and `check_design_topics` |
| C9 | Docs layout | `python -m sushicore.tools.documentation.check_docs_layout` |
| C10 | Docs truth | `python -m sushicore.tools.documentation.check_docs_truth` and `check_docs_facts` |
| C11 | Docs follow | `python -m sushicore.tools.documentation.check_docs_follow` |
| C12 | Changelog | `python -m sushicore.tools.documentation.check_changelog` |
| C13 | Source comments | `python -m sushicore.tools.documentation.check_source_comments` |
| C14 | Layering | `python -m sushicore.tools.layering.check_layering`; `check_module_graph`; `check_umbrella`; `check_agnostic` where `K_AGNOSTIC_PATHS` names folders |
| C15 | Test command | `<cli> test`, built on `sushicore.testing` |
| C16 | Test budget | the budget reader of `sushicore.testing`, called by the test command |
| C17 | Test shape | `python -m sushicore.tools.testing.check_test_mirror`, `check_test_sizes`, `check_test_value`, `check_test_odr`, `check_probes` |
| C18 | Tolerance helper | `sushicore/tools/testing/support/tolerance.hpp` in the package |
| C19 | Logging | `python -m sushicore.tools.logs.check_logging` |
| C20 | CI workflows | `python -m sushicore.tools.ci.check_workflows` |
| C21 | Tooling pin | `python -m sushicore.tools.checking.check_sushicore_pin`: `K_TOOLING_MINIMUM_VERSION` equals the CLI's `sushicore` pin |
| C22 | Module install | `python -m sushicore.tools.documentation.check_module_install` |
| C23 | Known findings | `python -m sushicore.tools.checking.known_findings` over `tools/known_findings.toml` |

Three more run with the check command and fill no row of the standard:

- `python -m sushicore.tools.documentation.check_agent_files`: the size and the traps of `AGENTS.md`,
  once the file has a `Packs:` line;
- `python -m sushicore.tools.security.check_secrets`: private keys and tokens with an issuer's prefix;
- `python -m sushicore.tools.duplication.check_duplication`: the code a change copies, printed as a note.

A line that opens with `note:` fails nothing. Read it before the commit.

## A rule written out

```python
def rule_block_ceiling(lines: list[str]) -> Iterator[Finding]:
    """Yields a finding for each comment block longer than eight lines."""
```

Nothing else in the checker changes.

## The module graph

`check_module_graph` fails on modules or headers that include each other in a circle and on an
include of a header another module keeps private. It judges the includes it resolves with certainty.
`<cli> map problems` shows the same findings with their reason and remedy.

A finding the owner keeps on purpose goes into `tools/accepted_findings.toml` with its reason, and
only the owner decides that. The checker fails on an entry that matches nothing any more. The format
is in SushiCore's `source/sushicore/map/README.md`.

## Known findings in detail

The check command passes the findings an entry of `known_findings.toml` allows. It fails:

- a finding no entry allows;
- a group found fewer times than its entry says;
- an entry found no more;
- an entry whose ID is not open.

`python -m sushicore.tools.checking.known_findings ROOT --write --backlog <ID>`
writes the list from the findings of the moment, once, when the checkers are adopted, and refuses to
overwrite one. `--replace` overwrites it; only the owner decides that, since it can hide a new finding.
