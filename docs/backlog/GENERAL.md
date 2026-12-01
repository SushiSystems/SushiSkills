# General

## Remaining work

| ID | Pri | State | Title | Done when | Blocked by | Source | Opened |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RW-2 | P2 | decision | Decide whether contributions from outside are accepted | the owner has named a contributor agreement, or ruled contributions out |  |  | 2026-10-19 |
| RW-3 | P2 | decision | Decide where C++ tests live | the owner has kept the `tests/` mirror, or moved C++ tests into their module at `modules/<tier>/<module>/tests/` |  |  | 2026-10-19 |
| RW-4 | P2 | decision | Decide whether the release tags are pushed | `v0.1.0` and `v0.1.1` are on the remote, or the owner has ruled them local |  |  | 2026-10-19 |
| RW-19 | P2 | decision | Name the licence of the shared code of conduct text | `NOTICE.md` names the licence of the Contributor Covenant text that `.github/CODE_OF_CONDUCT.md` adapts, or the owner replaces the text |  |  | 2026-10-19 |
| RW-35 | P1 | open | Carry the industrial testing design into every repository, wave by wave | every repository named in the Rework table of the testing design has measured, reworked and remeasured its suite, each in its own work folder |  | `docs/design/TEST_PIPELINE/README.md` | 2026-10-30 |
| RW-37 | P1 | decision | Run one repository's small and medium tests with JUnit and approve the time limits | the owner has run one measured baseline and the testing Time table holds limits calibrated from it, so the time lines can gate |  | `docs/agent/2026_11_03_INDUSTRIAL_TESTING/REPORT.md` | 2026-10-30 |
| RW-40 | P2 | blocked | Run sr test through the shared test options of sushicore once its gate is green | sr test takes the shared options and prints a time line from a real JUnit file | external: SushiRuntime's check_all is red on its feature branch |  | 2026-11-01 |
| RW-45 | P2 | open | Pilot mutation testing of the diff on host-compiled code in one repository | one repository prints surviving mutants on changed lines from its test command, and its time is recorded |  | `docs/design/TEST_PIPELINE/README.md` | 2026-11-03 |
| RW-53 | P1 | blocked | Make the closed-product licence drafts the LICENSE of SushiEngine and Project mobileRTS | both repositories carry the lawyer-reviewed licence with the repair right and the sunset clause, and a Trustee holds the deposit | external: a lawyer's review of the drafts | `docs/agent/2026_11_06_LICENCE_CHANGE/SPEC.md` | 2026-11-06 |
| RW-78 | P1 | open | Write the conformance list of every role the standard requires | skills/project-tools/references/conformance.md has one row for each role a doctrine skill names |  | `skills/project-tools` | 2026-12-01 |
| RW-79 | P1 | open | Make the doctrine skills name roles, not SushiCore paths, flags, counts or loggers | check_agnostic finds no sushicore name, tools/<area>/check_ path or checker count in skills/ |  | `skills` | 2026-12-01 |
| RW-80 | P1 | open | State one backlog of B-<n> entries in place of known issues and remaining work | no KI- or RW- ID form remains in skills/ or sushisystems/ outside changelog and archive |  | `skills/backlog` | 2026-12-01 |
| RW-81 | P1 | open | Separate the 1/10/120 s test timeouts from the 100 ms/5 s/30 s budgets | the testing skill states each set once with its meaning |  | `skills/testing` | 2026-12-01 |
| RW-82 | P2 | open | Write the layout and comment rulings K9, K10, K14, K15 and K16 into the skills | each ruling is one sentence in exactly one skill |  | `skills/repository-layout` | 2026-12-01 |
| RW-83 | P1 | open | Reduce the global CLAUDE.md and DISPATCH.md to roles and define the company-layer line | neither file names se, cmake, a check_*.py path or <cli>, and AGENTS.md's declaration line is defined |  | `claude` | 2026-12-01 |
| RW-84 | P1 | open | Map every conformance row to one SushiCore command in sushisystems-tooling | each conformance row has exactly one SushiCore command, with K1, K4, K5, K11, K12 and K17 stated |  | `sushisystems/sushisystems-tooling` | 2026-12-01 |

## Known issues

| ID | Origin | Symptom | Workaround | Fix | Source | Opened |
| --- | --- | --- | --- | --- | --- | --- |
