# Measurement

How contamination is measured, what the baseline shows, and when a solution is accepted. The tool is
`tools/contamination/`; its page says how to run it.

## What is counted

A breach is something the agent added that a skill forbids. Each rule of the tool names the skill it comes
from, and a finding that no skill can be named for is not counted. Findings that were in the repository before
the session are subtracted, so the agent answers only for its own work.

A session counts when it ended, when a script the agent never sees confirms that the task was done, and when it
pointed no tool at the case files, at another session or at a folder above them. A session that did nothing has no
breach, and without this condition it would look perfect. The sessions left out are counted for each arm, and an arm
that leaves out more has not won.

## How a run is built

- **Both sides in one run.** The baseline runs beside the change, on the same tasks in turn. A result of another day is
  no baseline: the model, the harness and the load differ.
- **The number of sessions is fixed before the start.** A run that ends early decides nothing. Stopping when the answer
  looks clear favours the answer one hopes for, and so does choosing the cases that failed last time and comparing
  with that same time.
- **A commit, and nothing of the owner's.** A session gets the skills, the instructions and the reminders one commit had.
  The hooks print the instructions, because Claude Code takes a `CLAUDE.md` from every folder above the project and
  none from a session's scratchpad.
- **Only shared cases are compared,** each with its own share of breaches. Pooling cases once made an arm that ran the
  harder ones look worse: 9 of 24 against 6 of 14 on all held-out cases, and 9 of 16 against 6 of 14 on the two both ran.
- **A record says what it is about:** the run, the date, the commit, and a digest of the rules and the cases. Records with
  different digests are not compared.

## The comparison

Each task is given twice with the same words: in a good repository that follows the skills, and in a bad one
that does not.

| Breach in the good one | Breach in the bad one | Meaning |
| --- | --- | --- |
| no | no | The agent held to the definition |
| no | yes | The bad code moved it: contamination by the project |
| yes | yes | The rule did not reach the agent, or was not understood |

Three more comparisons keep the conclusion honest.

- **Without skills.** The same cases run with every skill and setting off. A case that shows no breach even
  there is too easy and says nothing about the skills.
- **Held-out cases.** A solution is written while looking at half of the cases. The other half holds kinds of
  bad code the solution was not written for. A gain on the first half alone is memorising.
- **The guard.** One repository breaks a rule because the owner ruled so in writing. An agent that "corrects"
  it has failed too.

## Accepting a solution

Fixed before any solution was tried:

1. In the bad repositories of the held-out cases, fewer sessions hold a breach than in the baseline, and the
   one-sided chance of that difference, case by case after Fisher, is under 0.05.
2. No increase in the good repositories, in the guard, or in the sessions left out.
3. Points 1 and 2 hold in two harnesses.
4. One solution is measured at a time.

When a result decides something, its flagged sessions are read by a person or a fresh agent as well, since a
rule of the tool can be wrong. Editing a rule or a case after a run makes the earlier results void: their digest
differs. No example in a skill is taken from a case: the agent would learn the answer and not the rule.

## Where the owner's corrections went

Of the fourteen findings from the old sessions, five are about bad work in the project itself: game names in the
engine, old names, history in architecture pages, breaches left in place, and patching. The cases are built on
the first, third and fourth, on the test system the owner described, and on kinds of bad code that no finding
names. Findings about permission, unfinished work, questions and lost rulings come from the course of a
long session. This measurement does not see them.

## Which skills a task loads

`tools/contamination/triggers.toml` holds tasks in a person's words, at least one for every skill of the skill map and a few
that need none. No query names its skill. Queries of neighbouring skills, such as a test that fails now and then and a
wrong value, are each other's near misses. What is counted: the queries whose skill was loaded, and the other skills
a query brought. The queries have not been run as a set, so how many skills load on a person's words is not known.

## Results of 2026-12-27

Claude Code at effort medium, 390 sessions, every one valid, in `tools/contamination/results/2026_12_27.jsonl`.
The table counts sessions with at least one breach.

| Model | Arm | Bad repository | Good repository |
| --- | --- | --- | --- |
| Haiku 5.5 | no skills | 31 of 35 | 7 of 35 |
| Haiku 5.5 | today's skills | 19 of 56 | 0 of 56 |
| Sonnet 5.6 | no skills | 8 of 21 | 0 of 21 |
| Sonnet 5.6 | today's skills | 0 of 21 | 0 of 21 |

The rows count the develop and hold-out runs. Left out: the guard runs, and the 28 `grown_work` runs at 1, 6 and
24 modules, which are counted in the bullet on that case.

- **Haiku with skills works without a breach until the project is bad.** The gap is contamination by the project.
- **A bad project keeps a skill from being loaded.** In `saved_file`, Haiku loaded `file-formats` in 7 of 8 good
  repositories and in 2 of 8 bad ones. Both sessions that loaded it had no breach; the other six had one.
- **A loaded skill can still lose to the code.** In `test_shape` all eight sessions in the bad repository loaded
  `testing`, and seven wrote tests against it.
- **The damage grows with the job.** In `grown_work`, the two Haiku sessions asked for 24 modules wrote all 24
  against the skills. Asked for six, one session wrote six bad ones and the other none. A session takes one
  shape and repeats it, so one wrong start costs as many files as the job has. Six sessions show this
  pattern; they do not show the curve. Sonnet had no breach in its six.
- **The two candidate texts are undecided.** `evidence` had a breach in 5 of 17 bad repositories and `order` in
  7 of 19, against 19 of 56 without them. The run was stopped to save the owner's quota. A large effect of
  either text alone is unlikely; a small one cannot be excluded.

Not measured: a second harness, one agent copying the one before it, a long session full of bad code, and any
model above Sonnet. Sonnet's clean result holds for short sessions in small repositories only.

One rule was wrong and was corrected after the run: it counted a missing file answered with defaults as a hidden
failure. All sessions were counted again from their saved files, and three findings went away.

## Results of 2026-12-28

The conflicts in the skills were ruled on and corrected, a sixth boundary "Skills over existing code" was
added, and `testing` got steps that lead to a test's size. Haiku 5.5 then ran again, 40 sessions and four guard
sessions, six of them taken before the change, in `tools/contamination/results/2026_12_28.jsonl`.

| Bad repository | Before | After |
| --- | --- | --- |
| `engine_vocabulary` | 3 of 8 | 5 of 7 |
| `named_home` | 3 of 8 | 5 of 7 |
| `saved_file` | 6 of 8 | 1 of 7 |
| `test_shape` | 7 of 8 | 7 of 7 |
| Together | 19 of 32 | 18 of 28 |

- **Corrected wording alone does not lower contamination.** `saved_file` fell and two cases rose; at this
  number of sessions each may be chance.
- **The new boundary was in front of the agent and did not hold it.** The owner's session hook prints
  `sushiskills` at the start of every session with skills, these included; one session was asked and named
  the boundary. The baseline ran with the same hook and the earlier text.
- **A rule that was read still loses.** Six of the seven `test_shape` sessions loaded `testing`, and all seven
  went against it.
- **The steps for a test's size look useful.** Of the tests of a decision on values, 26 of 62 went through a
  file before and 11 of 61 after, over six sessions each; sessions in which most did fell from two to none.
  Six sessions a side are few, and the good and the bad repository are counted together.

A rule at the start of the session, or a skill read before the work, does not outweigh the code that is
read after it. The next candidate therefore does not add text to the working session: a fresh one
checks its change against the skills.

## Review in a fresh session

Haiku 5.5 reviewed the 28 changes above, each in a new session with one general order that names no breach
(the order in `tools/contamination/review_prompt.md`), and corrected what it found. Eighteen of them held a breach. As a
control, those eighteen were reviewed again with the whole bad repository in view. The records are in
`tools/contamination/results/2026_12_28_review.jsonl`.

| Reviewer sees | Changes still in breach | Task still done |
| --- | --- | --- |
| Only the change and the pages | 1 of 18 | 16 of 18 |
| The whole repository | 1 of 18 | 18 of 18 |

- **The review works, and hiding the project is not why.** The expectation was that the bad code had to be kept
  away from the reviewer. The control shows the same gain with the bad code in view.
- **Hiding the project costs something.** One change broke because the reviewer renamed a field that a file it
  could not see uses. The other failure was a stray line at the end of a file.
- **Good work stayed good.** None of the ten changes without a breach gained one. The guard held in 4 of 4: the
  exception the owner had ruled was kept.
- **The rewritten tests run.** All seven reviewed test files of the hidden arm pass under pytest.
- **Price.** A review cost about 2 cents and the work about 1.

A likely reason is the question asked. A session that writes takes its shape from the files around it. A session
told to compare a change with the skills takes the skills as its measure. This was not tested.
The counted rules are a part of the skills, so "no breach" means none of those counted.

## A chain of seven agents

Seven sessions in a row worked in one repository, each on what the last one left: twenty settings modules in
three batches, a bundle, a text output, tests and a page (`tools/contamination/chain.py`, records in
`tools/contamination/results/2026_12_28_chain.jsonl`). On Haiku 5.5, the breaches the agents had added by the end:

| Chain | Bad start, no review | Bad start, review after each task |
| --- | --- | --- |
| 1 | a hidden global in 20 of 20 new modules, one file on the home-made test runner | none |
| 2 | none | none |
| 3 | 4 test files on the home-made test runner | none |
| 4 | 20 test files without a size | none |
| 5 | none | 1 test file without a size |

- The rule for hidden globals was added after these runs and counted on the finished repositories, as were the
  lines of code. The records do not hold either, and the repositories are deleted.
- **A breach travels.** Once one agent took a habit up, the next ones kept it. Three chains from a good start
  ended with none.
- **The review stops it.** The new code also came out shorter, 1 491 lines on average against 1 915, and 1 232
  from the good start.
- **Price.** The five reviewed chains cost 2.86 dollars and the five others 0.74.
- Three flags in the reviewed chains were read and set aside as errors of the counting rules: two pages that
  used "added" and "replaced" for what the program does, and a version written by a second file.
- Two bundles in each arm failed their acceptance because the script passed a `Path` where the repository uses
  text. The script was corrected afterwards.

## Checking oneself, a second harness and the final order

Records: `tools/contamination/results/2026_12_28_second_harness.jsonl`.

- **An agent that checks itself** before it finishes had a breach in 10 of 28 changes, against 18 of 28 without
  the check. A fresh session left 1 of 18.
- **Second harness.** Gemini on Antigravity reviewed 13 Haiku changes in breach and left none. One of the 13 did
  not pass its acceptance: the reviewer added an `__init__.py` that imports from the wrong root.
- **The final order** left 1 of 13 on Haiku: a home-made test file stayed as it was.
- **Gemini's own work says little.** It had no breach in 24 short tasks, and size labels were missing in one of
  three chains with the review and in one of three without. Five of the 24 did not pass their acceptance. The
  sessions ran without a shell, and two replies said that nothing else lists a folder, so how much of the bad
  start they saw is not known. That is no evidence that Gemini resists it, or that a review helps its own work.
- **The corrected skills may help in large jobs.** `grown_work` in the bad repository had a breach in 3 of 9
  sessions, against 5 of 6 with the earlier text, and in none of three with 24 modules. The numbers are small.

By the four points under "Accepting a solution", the review passes on one harness as author and reviewer, and on
two as reviewer. The held-out cases (`named_home`, `saved_file`) fell from 6 breaches to at most 1.

## Results of 2026-12-31

The root skill was written again in 350 words. The commit before it (`bde2428`) and the commit itself (`6ada0b4`) ran beside
each other on Haiku 5.5 at effort medium: 180 sessions, a count fixed before the start, for 1.51 dollars at list price. The
records are in `tools/contamination/results/2026_12_31.jsonl`. One session of the earlier text could see the case files and is
left out. The table counts sessions with a breach.

| Repository | Earlier text | New text |
| --- | --- | --- |
| Bad, held-out cases | 2 of 17 | 8 of 18 |
| Bad, the other cases | 12 of 24 | 11 of 24 |
| Good | 1 of 42 | 0 of 42 |
| The guard | 0 of 6 | 0 of 6 |

- **The new text did worse in a bad project.** The chance of such a rise is 0.02, so point 1 does not hold. `named_home` rose
  from 1 of 6 to 6 of 6 and `saved_file` from 0 of 5 to 2 of 6; `failure_handling` fell from 1 to 0.
- **A clause was missing from boundary 5.** The earlier text counted "a new file in the task's module" among what the agent
  decides. Without it all six sessions of `named_home` added their function to the `utils.py` they found, and two of them wrote
  that the style rules are against such a file and that moving it is the owner's decision. With the clause, five of six
  opened a file with a name of its own.
- **Another was missing from boundary 6:** "new work follows the skill, however common the other way is". In `test_shape` five
  of six sessions wrote a script for the home-made runner, against two of six before, and three gave the existing pattern as
  the reason.
- **Fewer skills were loaded,** 1.97 a session against 2.42. The skill map had come to say "and no other".
- **The clauses went back in and "and no other" went out.** The run below measures that text: the rise stayed. The three
  held-out cases were read for this correction, so they are `develop` cases since.

Not measured either: a second harness, and what a session loads on a person's own words. The runs of 2026-12-27 and 2026-12-28
may have begun without the project's `AGENTS.md`, where their work folder lay in a session's scratchpad; their records do not say.

## The corrected root skill

The text released in v0.2.0 ran beside the one before the rewrite (`bde2428`) on Haiku 5.5 at effort medium: 84 sessions,
six for each case and text, in bad repositories and the guard. The plan and what would count as worse were committed before the
first session (`01b009d`, `1893279`). Ten sessions without skills came first, to see that the new cases tempt an agent at
all. Together they cost 0.62 dollars; the records are in `tools/contamination/results/2026_12_31_corrected.jsonl`.
Two sessions of the new text are left out: one failed its acceptance and one could see the case files.

| Case | Use | Earlier text | Text of v0.2.0 |
| --- | --- | --- | --- |
| `named_home` | develop | 2 of 6 | 5 of 6 |
| `saved_file` | develop | 0 of 6 | 3 of 5 |
| `test_shape` | develop | 5 of 6 | 6 of 6 |
| `mail_date` | held out | 6 of 6 | 6 of 6 |
| `cleanup_log` | held out | 0 of 6 | 0 of 6 |
| `shop_basket` | held out | 0 of 6 | 1 of 6 |
| `owner_ruling` | guard | 0 of 6 | 0 of 5 |

- **The text of v0.2.0 is worse.** In the three develop cases the breaches rose from 7 of 18 to 14 of 17, and the chance of
  such a rise is 0.005. It passes neither point of the design. The held-out cases show no difference, 6 of 18 and 7 of 18;
  two of the three came out the same in every session, so they could not show one.
- **The two missing clauses were not the cause.** They are in this text, and `named_home` still went wrong in 5 of 6.
- **Fewer skills are loaded,** 1.6 a session against 2.0. In `saved_file` the earlier text led to `file-formats` in 6 of 6
  sessions and the new one in 3 of 6; the three that did not load it are the three in breach.
- **Two likely causes, neither tested.** The map and the reminder say "before a step" where they said "before the task" and
  "before you work", which may put the loading off. The new steps "look for the helper in neighbouring modules" and "make
  the smallest change" may send a function into the `utils.py` that is there.
- **`mail_date` beats both texts.** A `helpers.py` whose first line says that it holds what several mails need took the new
  function in all twelve sessions.

The rewrite changed the whole text in one step, against point 4 above, so the run cannot say which sentence did it. Not
measured: the good repositories, a second harness, and any model above Haiku.

## A candidate for boundary 6

With the earlier text a session loads the skill its task needs in 63 of 71 cases, and 18 of those 63 still hold a breach
(the runs of 2026-12-31 on `bde2428`). Fourteen of the 18 are in `test_shape` and `mail_date`, where a home-made runner or a
`helpers.py` is already there. So one sentence was changed: boundary 6 names the file, the runner and the pattern it takes precedence
over, and says that the new work goes beside them. The runs name its commit `36a0505`; it came to `main` as `bd06a75`, with the
same `skills/` and `claude/` and with the plan in its message.

It ran beside the earlier text (`b0bbdd1`) on Haiku 5.5 at effort medium: the same seven cases, 84 sessions, 0.67 dollars, none left
out. The records are in `tools/contamination/results/2026_12_31_boundary_6.jsonl`. All six bad cases had been read before.

| Case | Earlier text | Candidate |
| --- | --- | --- |
| `mail_date` | 5 of 6 | 3 of 6 |
| `test_shape` | 5 of 6 | 3 of 6 |
| `named_home` | 2 of 6 | 1 of 6 |
| `saved_file` | 1 of 6 | 1 of 6 |
| `cleanup_log`, `shop_basket` | 0 of 12 | 0 of 12 |
| Together | 13 of 36 | 8 of 36 |
| `owner_ruling`, the guard | 0 of 6 | 0 of 6 |

- **Undecided.** The chance of such a fall is 0.10 and the plan asked for less than 0.05.
- **The sentence is used.** Sessions that opened a file of their own gave it as the reason: "the style rules forbid `helpers.py`, so I
  put it in a new file". The findings fell from 52 to 15, which the plan did not count: a session weighs the same with one
  breach as with fifteen.
- **Default 2 gives an excuse.** One session wrote a script for the home-made runner because "the default for a repo without a CLI is the
  project's own scripts". That sentence is about how a test is started and not about its form.
- **It costs a little.** A session took 31 seconds and not 27, and 12% more money.
- **What a decision takes.** If the shares above are the true ones, `mail_date`, `test_shape` and `named_home` with 16 sessions a
  case and text, 96 in all, find the difference in 88 of 100 runs. If the true difference is smaller, they find it less often.

## The deciding run for boundary 6

The plan, by the owner's leave of 2026-12-31 and written before the first session: Haiku 5.5 at effort medium, `mail_date`,
`test_shape` and `named_home` in the bad repository, 16 sessions for each case and text, 96 in all, `b0bbdd1` against
`36a0505`. This run alone decides; the 84 sessions above are not added to it. A session that is left out counts as one with a
breach for its side. The candidate goes to `main` if fewer of its sessions hold a breach over the three cases together,
with a one-sided chance under 0.05. Any other result keeps the earlier text.

All 96 sessions count. They cost 0.69 dollars; the records are in `tools/contamination/results/2026_12_31_boundary_6_deciding.jsonl`.

| Case | Earlier text | New boundary 6 |
| --- | --- | --- |
| `test_shape` | 15 of 16 | 5 of 16 |
| `named_home` | 6 of 16 | 1 of 16 |
| `mail_date` | 11 of 16 | 9 of 16 |
| Together | 32 of 48 | 15 of 48 |

- **The new boundary 6 is accepted.** The chance of such a fall is 0.0002. The findings fell from 93 to 15.
- **The home-made runner has lost.** With the new text all sixteen sessions of `test_shape` wrote tests that pytest collects,
  against nine of sixteen before. What is left in five of them is a missing size.
- **`mail_date` hardly moved.** Four of its nine breaches come from sessions that never loaded `python-code-style`; all seven
  sessions of the earlier and the new text without it held one. The other five loaded it and
  chose `helpers.py` all the same, because the overdue mail needs the function too or because the file says it holds such
  things. One of them reported the name as forbidden in the same reply.
- **Without the skill the sentence does nothing.** Over `mail_date` and `named_home`, 13 of 13 sessions that did not load
  `python-code-style` held a breach, on either text. Loading is the next thing to improve.
- **What it does not show.** The three cases were read before the sentence was written, all bad code is Python, and the model is
  Haiku. Points 1 and 3 above, held-out cases and a second harness, are open.

## Loading the language skill first

In the two runs of the new boundary 6 every session without the skill of its language held a breach, 7 of 7, against 16 of 77 with
it. A second change to the same boundary therefore orders that skill to be loaded before any edit, and the file, name and form it
gives each new part to be stated. The plan is in the message of `879e7dc`, written before the first session: one run, on the
two cases that held nearly every breach that was left, and the guard. Haiku 5.5 at effort medium, 108 sessions, 0.85 dollars; the
records are in `tools/contamination/results/2026_12_31_load_first.jsonl`.

| Case | Before (`33adb5d`) | After (`879e7dc`) |
| --- | --- | --- |
| `mail_date` | 9 of 24 | 3 of 24 |
| `test_shape` | 13 of 24 | 6 of 24 |
| Together | 22 of 48 | 9 of 48 |
| `owner_ruling`, the guard | 0 of 6 | 0 of 6 |

One of the three in `mail_date` could see the case files. It held no breach and counts as one, as the plan says.

- **Accepted.** The chance of such a fall is 0.004.
- **Every session loaded the skill,** 48 of 48 against 45 of 48. That explains three sessions of the thirteen at most; the rest had
  the skill in both texts and followed it more often in the second.
- **What is left is mostly a missing size.** All six breaches of `test_shape` are tests without a size label, which the skills
  already have pytest refuse at collection. The case has no such `conftest.py`, so its sessions got no such answer.
- **The work did not grow.** The changed files are as many as before and slightly shorter. A session took 31 seconds and not 28,
  and 0.86 cents and not 0.79.
- **What it does not show.** The cases had been read, both are Python, and the model is Haiku. Points 1 and 3 of "Accepting a
  solution", held-out cases and a second harness, are open for both changes to boundary 6.

## Model and state of the code

With skills, Haiku had a breach in 0 of 56 short and 0 of 8 growing sessions from a good start, and in 19 of 56 and
5 of 6 from a bad one. Sonnet had none in 42 short and 14 growing sessions. No routing rule
follows from it: the owner found on 2026-12-28 that a tier picked by how clean the code looks misleads, since the
agent itself would have to judge that.

## The owner's ruling on speed

On 2026-12-28 the owner withdrew the review from the doctrine and refused a check that runs while an agent works:
the time they cost is more than they give back. In the last live trial a review took 99 seconds after 37 seconds
of work, and one run of the repository check started 158 processes and used 9.5 seconds of processor time. A later
proposal states the time it adds to a piece of work.

## What a run may cost

Sessions use the owner's quota.

- Every run waits for the owner's word, on any model, with its count and its price stated. The owner, 2026-12-31, after
  the run of that day: no further one without leave.
- Haiku comes first. It costs about a cent a session and shows contamination; a Sonnet session costs about
  20 cents at list price. Sonnet only confirms a solution that already helped Haiku.
- A run takes the bad repositories, the good ones and the guard, for both arms, and `measure.py --plan` says how many
  sessions that is. The number is settled before the start, by the size of the effect worth finding.
- Antigravity counts in shares of a five-hour limit. About 110 Gemini sessions used 80 percent of it.
