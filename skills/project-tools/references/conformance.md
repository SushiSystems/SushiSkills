# Conformance

**Describes:** the roles every implementation of this standard carries

Each row is one role a repository's tooling fills. An implementation names, for each row, the
command or checker that fills it, and tests itself against every row. A row marked "when" applies
only to a repository that has what it names. The IDs are stable; a role that goes keeps its ID
retired, never reused.

| ID | Role | Required behaviour | Rule in |
| --- | --- | --- | --- |
| C1 | Check command | One command runs every checker and the tests; prints only failures; exits 1 on a finding | `project-tools` |
| C2 | Hooks | Tracked hooks run the check on the staged copy and the commit-message check; installed once per clone | `project-tools`, `commits` |
| C3 | Backlog read | Lists entries, shows one, prints the next by priority and age, lists the open entries on a path | `backlog` |
| C4 | Backlog write | Adds an entry with ID `B-<n>`, never reused; changes a column; closes an entry and prints its changelog line | `backlog` |
| C5 | Backlog check | Fails on a malformed or duplicate entry and on an entry past its priority's limit | `backlog` |
| C6 | Commit trailer | Fails a commit whose message lacks `Backlog: B-<n>` or `Backlog: none (<reason>)`, or breaks the subject grammar | `commits`, `backlog` |
| C7 | Design read | Lists topics with status, shows one, prints the topic that owns a path | `design` |
| C8 | Design check | Fails on a topic out of format or a module two topics own | `design` |
| C9 | Docs layout | Fails on a page outside the tree or not reachable from `docs/README.md` | `documentation` |
| C10 | Docs truth | Fails on a link, path or public name a page cites that does not exist | `documentation` |
| C11 | Docs follow | Fails a commit that changes a described file without its page, unless the message says why | `documentation` |
| C12 | Changelog | Fails on a changelog without `Unreleased` on top or an entry out of shape | `documentation` |
| C13 | Source comments | Fails on a missing or foreign licence block and on a file block out of shape | `source-comments` |
| C14 | Layering | Fails on an import that crosses a module boundary the repository forbids | `repository-layout` |
| C15 | Test command | Runs the tests by tier with timeouts of 1 s, 10 s and 120 s | `testing` |
| C16 | Test budget | Reads the run times and fails a tier over its budget of 100 ms, 5 s or 30 s per test | `testing` |
| C17 | Test shape | Fails on a source file without its mirrored test file | `testing` |
| C18 | Tolerance helper | One comparison helper for floating-point results, provided, never copied by hand; when the repository compares floating-point results | `testing` |
| C19 | Logging | Fails on output written around the project's logger | `logging` |
| C20 | CI workflows | Fails on a workflow that skips the check command or a required platform; when the repository has CI | continuous-integration, where installed |
| C21 | Tooling pin | Fails when the repository's recorded tooling version and its install pin differ; when the tooling is a package | `dependencies` |
| C22 | Module install | Fails on a module without the install elements; when the repository is a module | module-install, where installed |
| C23 | Known findings | A list of known findings that only shrinks, each line naming an open entry | `project-tools` |
