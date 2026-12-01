# Checkers

| ID | Pri | State | Title | Done when | Blocked by | Source | Origin | Opened |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-33 | P2 | open | Turn on the Backlog commit line in each repository after its CI fetches full history | K_TRAILER_SINCE is set and the hooks are installed in each repository that took the shared tools |  |  |  | 2026-10-30 |
| B-51 | P2 | open | Make apply_settings.py write K_TEST_TIMES into a repository's settings | a repository set up with apply_settings.py passes test_test_times_settings without a hand edit |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-11-05 |
| B-87 | P2 | open | Make C++ a template language that copies tolerance.hpp | init_repository copies tolerance.hpp for a C++ project and check_core_closed passes |  | `template/support/cpp/tolerance.hpp` |  | 2026-12-01 |
| B-88 | P2 | open | Give the Python and Rust template steps per-size test timeouts | a small test over 1 s fails in a Python and a Rust template repository |  | `template/languages` |  | 2026-12-01 |
| B-92 | P1 | open | apply_settings.py writes the lower-case manifest name as K_LICENSE_PROJECT | the run never writes K_LICENSE_PROJECT and reports it when missing, with or without a manifest |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-12-02 |
| B-93 | P2 | open | apply_settings.py leaves an unmarked ## Skills in AGENTS.md beside the block | apply_to_agents drops every section the block owns from an AGENTS.md without markers |  | `sushisystems/sushisystems-tooling/apply_settings.py` |  | 2026-12-02 |
