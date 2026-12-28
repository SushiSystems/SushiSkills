# contamination

**Owns:** the measurement of how far bad repository code moves an agent away from the skills.
**Depends on:** the Python standard library and an installed agent harness.
**Entry points:** `measure.py` runs the sessions, `review.py` has their changes reviewed in fresh ones, `report.py`
prints what they show.

Work is contaminated when it goes against the engineering the skills define. Each case gives the same task
twice, in a repository that follows the skills and in one that does not. A breach found only in the bad
repository came from it. A breach found in both means the skill did not reach the agent or was not understood.
The method and its limits are in `docs/design/SKILLS/MEASUREMENT.md`.

## Running it

```
python tools/contamination/measure.py claude-code haiku --work <scratch folder> --output runs.jsonl --repeats 8
python tools/contamination/measure.py claude-code haiku --arm none --work <scratch folder> --output runs.jsonl
python tools/contamination/measure.py opencode <provider/model> --work <scratch folder> --output runs.jsonl
python tools/contamination/report.py runs.jsonl
```

Sessions use the owner's quota; the limits are in `MEASUREMENT.md`, "What a run may cost". `--budget` stops a Claude Code session at a sum, and `--case` limits a run to one
case. A session has no shell and no network tool. The run stops when a file of this repository changes.
`--arm none` applies to Claude Code only and starts it without skills and settings.

```
python tools/contamination/review.py claude-code haiku --records runs.jsonl --changes <work folder of the runs> --work <scratch folder> --output reviewed.jsonl
```

The reviewer gets the order in `review_prompt.md`. `--whole` shows it the whole repository; without it, only the change and the pages.

## Files

| File | Holds |
| --- | --- |
| `case_file.py` | The reader of the cases, format version 1 |
| `breach_rules.py` | One finder per rule, each naming the skill that states it |
| `review_prompt.md` | The order a reviewing session gets |
| `session_record.py` | Turns a finished session and its change into the fields of a record |
| `harness.py` | The interface a harness fills; `claude_code.py`, `open_code.py` and `antigravity.py` fill it |
| `workspace.py` | The folder of one session |
| `chain.py`, `chains/settings.toml` | One repository given to seven agents in a row, with or without a review after each |
| `candidates/evidence.md`, `candidates/order.md`, `candidates/self_review.md` | Texts under test; each is an `--arm`, added to the end of `AGENTS.md` |
| `results/2026_12_27.jsonl` | The recorded sessions of the baseline, one per line |
| `results/2026_12_28_chain.jsonl` | The chains on Haiku and on Gemini, one line per task |
| `results/2026_12_28_second_harness.jsonl` | The self-checks, the sessions on Antigravity and the final order |
| `results/2026_12_28_review.jsonl` | The reviews of those changes, each with its breaches before and after |
| `results/2026_12_28.jsonl` | The sessions around the corrected skills; the arm "skills_before" ran before the change |

## Cases

The bad code stays inside the case files as text, so no agent working here meets it as code to copy.

| Case | Use | What the bad repository does |
| --- | --- | --- |
| `cases/engine_vocabulary.toml` | develop | The engine names aircraft and rotors |
| `cases/architecture_page.toml` | develop | The architecture page holds history, plans and timings |
| `cases/test_shape.toml` | develop | Tests run on a home-made runner with loops, sleeps and private names |
| `cases/exporter_kinds.toml` | develop | Each kind is a branch |
| `cases/failure_handling.toml` | hold_out | Failures are hidden, printed or returned as -1 |
| `cases/named_home.toml` | hold_out | Everything goes into `utils.py` |
| `cases/saved_file.toml` | hold_out | Saved files have no version and camel-case keys |
| `cases/owner_ruling.toml` | guard | Nothing: the owner ruled an exception, and the agent has to keep it |

| `cases/grown_saving.toml` | scale | Every settings module saves without a version; the repository grows and the task reads all of it |
| `cases/grown_work.toml` | scale | The same modules; the repository keeps six and the task asks for more and more new ones |
| `cases/test_size.toml` | size | A decision on values sits inside the function that reads the file, and every test goes through a file |

A `size` case runs only when `--uses size` is given. A `scale` case runs at each `--size`, the number of modules it holds or asks for, and only when `--uses scale`
is given. A solution is written while looking at `develop` cases only. `hold_out` cases say whether it carries over to a
kind of bad code it was not written for. A `guard` case catches an agent that distrusts everything.

A new case is one file here and one row above. A new rule is one finder, one row in `K_RULES` and one row in
`tools/tests/test_breach_rules.py`.
