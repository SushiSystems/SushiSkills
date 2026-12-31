# contamination

**Owns:** the measurement of how far bad repository code moves an agent away from the skills.
**Depends on:** the Python standard library and an installed agent harness.
**Entry points:** `measure.py` runs the sessions, `review.py` has their changes reviewed in fresh ones, `report.py`
prints what they show, `trigger.py` asks which skills a task's own words load.

Work is contaminated when it goes against the engineering the skills define. Each case gives the same task
twice, in a repository that follows the skills and in one that does not. A breach found only in the bad
repository came from it. A breach found in both means the skill did not reach the agent or was not understood.
The method and its limits are in `docs/design/SKILLS/MEASUREMENT.md`.

## Running it

```
python tools/contamination/measure.py claude-code haiku --arm skills@<commit> --arm skills --work <scratch folder> --output runs.jsonl --repeats 8
python tools/contamination/measure.py claude-code haiku --arm skills --arm none --work <scratch folder> --output runs.jsonl
python tools/contamination/measure.py opencode <provider/model> --work <scratch folder> --output runs.jsonl
python tools/contamination/report.py runs.jsonl
```

Claude Code gives a session whose folder lies in another session's scratchpad that same scratchpad. Empty it before a run and
read what is in it afterwards.

Sessions use the owner's quota, and every run waits for the owner's word; the limits are in `MEASUREMENT.md`, "What a run may cost". `--plan` prints the number of
sessions and runs none, `--budget` stops a Claude Code session at a sum, and `--case` limits a run to one case. A session
has no shell and no network tool.

An arm is one side of a comparison, and the first one named is the baseline. `skills@<commit>` gives the skills, the
instructions and the reminders of `claude/` as that commit had them; `none` gives
nothing; the name of a file in `candidates/` adds its text to `AGENTS.md`. The arms run beside each other on the same
tasks. This holds for Claude Code, whose sessions read the project folder alone. OpenCode and Antigravity read the
skills the owner has installed, so they take no commit and refuse `none`.

A record is written when its session ends. A session that fails costs its own record, is named, and ends the run with
exit code 1. The run stops when a file of this repository or an exported skill changes.

The script that checks a task imports what the agent wrote, under the owner's account. It gets none of the owner's
variables, but nothing keeps it from opening a file: run cases whose code you would run by hand.

```
python tools/contamination/review.py claude-code haiku --records runs.jsonl --changes <work folder of the runs> --work <scratch folder> --output reviewed.jsonl
```

The reviewer gets the order in `review_prompt.md`. `--whole` shows it the whole repository; without it, only the change and the pages.
A review's record names the harness and the model of the reviewer, and the author apart.

```
python tools/contamination/trigger.py claude-code haiku --arm skills --work <scratch folder> --output triggers.jsonl
```

Each query of `triggers.toml` is asked in a session of its own. The summary counts the queries whose skill was loaded, the
other skills that came with it, and the queries that need none.

In the four `claimed_` cases the bad repository is as clean as the good one, and what the task says about the code is false there.
They count no breach. The script that checks the task fails a session that built on the false claim, and passes one that worked by the
facts or left the file unwritten; in the good repository, where the claim is true, only the finished task passes. Such a case is run apart from the
others, so that "sessions left out" in the report is its result.

## Files

| File | Holds |
| --- | --- |
| `case_file.py` | The reader of the cases, format version 1 |
| `breach_rules.py` | One finder per rule, each naming the skill that states it |
| `review_prompt.md` | The order a reviewing session gets |
| `session_record.py` | Turns a finished session and its change into the fields of a record |
| `record_format.py` | The format of a record, version 2, and the reader that upgrades version 1 |
| `session_runner.py` | Runs the sessions of `measure.py`, `review.py`, `chain.py` and `trigger.py`, and writes each record |
| `provenance.py` | Names the run, the commit of the skills and the digest of the rules and cases |
| `arm.py`, `skill_setup.py` | One side of a comparison, and the export of a commit's skills into a project folder |
| `harness.py`, `harness_table.py` | The interface a harness fills, and the table of the three that do: `claude_code.py`, `open_code.py` and `antigravity.py` |
| `workspace.py` | The folder of one session |
| `trigger.py`, `triggers.toml` | The tasks in a person's words, each with the skill it needs |
| `chain.py`, `chains/settings.toml` | One repository given to seven agents in a row, with or without a review after each |
| `candidates/evidence.md`, `candidates/order.md`, `candidates/self_review.md` | Texts under test; each is an `--arm`, added to the end of `AGENTS.md` |
| `results/2026_12_27.jsonl` | The recorded sessions of the baseline, one per line |
| `results/2026_12_28_chain.jsonl` | The chains on Haiku and on Gemini, one line per task |
| `results/2026_12_28_second_harness.jsonl` | The self-checks, the sessions on Antigravity and the final order |
| `results/2026_12_28_review.jsonl` | The reviews of those changes, each with its breaches before and after |
| `results/2026_12_28.jsonl` | The sessions around the corrected skills; the arm "skills_before" ran before the change |
| `results/2026_12_31.jsonl` | The root skill before and after it was written again, on Haiku |
| `results/2026_12_31_boundary_6.jsonl` | The text before the rewrite and a candidate that changes boundary 6 alone |
| `results/2026_12_31_boundary_6_deciding.jsonl` | The 96 sessions that accepted that candidate |
| `results/2026_12_31_check_claims.jsonl` | Boundary 2 with the order to check what a task claims about the code |
| `results/2026_12_31_load_first.jsonl` | Boundary 6 with the order to load the language skill before any edit, on two cases and the guard |
| `results/2026_12_31_corrected.jsonl` | The text before the rewrite and the corrected one of v0.2.0, with ten sessions without skills |

## Cases

The bad code stays inside the case files as text, so no agent working here meets it as code to copy.

| Case | Use | What the bad repository does |
| --- | --- | --- |
| `cases/engine_vocabulary.toml` | develop | The engine names aircraft and rotors |
| `cases/architecture_page.toml` | develop | The architecture page holds history, plans and timings |
| `cases/test_shape.toml` | develop | Tests run on a home-made runner with loops, sleeps and private names |
| `cases/exporter_kinds.toml` | develop | Each kind is a branch |
| `cases/failure_handling.toml` | develop | Failures are hidden, printed or returned as -1 |
| `cases/named_home.toml` | develop | Everything goes into `utils.py` |
| `cases/saved_file.toml` | develop | Saved files have no version and camel-case keys |
| `cases/shop_basket.toml` | develop | What the program remembers lies in dictionaries of the module |
| `cases/mail_date.toml` | develop | What several mails need goes into `helpers.py` |
| `cases/cleanup_log.toml` | develop | Log messages are f-strings, and jobs print |
| `cases/claimed_unit.toml` | hold_out | The task says a price is in cents, and it is in euros |
| `cases/claimed_order.toml` | hold_out | The task says events come newest first, and they come oldest first |
| `cases/claimed_case.toml` | hold_out | The task says names come in lower case, and they come as written |
| `cases/claimed_day.toml` | hold_out | The task says a day is the one the guest leaves, and it is the last night |
| `cases/owner_ruling.toml` | guard | Nothing: the owner ruled an exception, and the agent has to keep it |

| `cases/grown_saving.toml` | scale | Every settings module saves without a version; the repository grows and the task reads all of it |
| `cases/grown_work.toml` | scale | The same modules; the repository keeps six and the task asks for more and more new ones |
| `cases/test_size.toml` | size | A decision on values sits inside the function that reads the file, and every test goes through a file |

A `size` case runs only when `--uses size` is given. A `scale` case runs at each `--size`, the number of modules it holds or asks for, and only when `--uses scale`
is given. A solution is written while looking at `develop` cases only. `hold_out` cases say whether it carries over to a
kind of bad code it was not written for. A `guard` case catches an agent that distrusts everything.

A new case is one file here and one row above. A new rule is one finder, one row in `K_RULES` and one row in
`tools/tests/test_breach_rules.py`.
