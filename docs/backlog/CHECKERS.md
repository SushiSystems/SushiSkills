# Checkers

| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-33 | P2 | open | Turn on the Backlog commit line in each repository after its CI fetches full history | K_TRAILER_SINCE is set and the hooks are installed in each repository that took the shared tools |  |  |  | 2026-10-30 |
| B-51 | P2 | open | Make apply_settings.py write K_TEST_TIMES into a repository's settings | a repository set up with apply_settings.py passes test_test_times_settings without a hand edit |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-11-05 |
| B-87 | P2 | open | Make C++ a template language that copies tolerance.hpp | init_repository copies tolerance.hpp for a C++ project and check_core_closed passes |  | `template/support/cpp/tolerance.hpp` |  | 2026-12-01 |
| B-88 | P2 | open | Give the Python and Rust template steps per-size test timeouts | a small test over 1 s fails in a Python and a Rust template repository |  | `template/languages` |  | 2026-12-01 |
| B-89 | P2 | open | apply_settings.py keeps ## Skills in CLAUDE.md though the AGENTS.md block holds it | apply_to_claude drops every section the CLAUDE_TEMPLATE.md block owns and keeps the repository's own lines |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-12-02 |
| B-90 | P2 | open | apply_settings.py writes the K_LOGGER_* constants into SushiLog | a repository whose manifest names sushilog gets no K_LOGGER_* constant; every other repository gets all three |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-12-02 |
| B-91 | P2 | open | apply_settings.py never writes K_LICENSE_PROJECT | a repository with a manifest and no K_LICENSE_PROJECT gets it from the manifest name; one without a manifest gets a report and no value |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-12-02 |
