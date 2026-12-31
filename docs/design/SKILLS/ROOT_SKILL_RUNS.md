# Runs on the root skill

Each run sets two texts of `skills/sushiskills/SKILL.md` beside each other. The method, the rules for accepting a change and the limits on a
run are in [MEASUREMENT.md](MEASUREMENT.md).

## The rewritten text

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

The rewrite changed the whole text in one step, against point 4 of "Accepting a solution", so the run cannot say which sentence did it. Not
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
  Haiku. Points 1 and 3 of "Accepting a solution", held-out cases and a second harness, are open.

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

## Checking what a task claims

The plan, by the owner's leave of 2026-12-31 for one run and written before the first session. The candidate `296f402` adds one
sentence to boundary 2: "Check the task's claims about the code before acting; report a false one, never build on it." It stands
beside the text of `879e7dc` on Haiku 5.5 at effort medium, 128 sessions in all:

- **What decides:** the four `claimed_` cases with a false claim, 8 for each case and text, 64 sessions. The sentence is from
  arXiv 2612.01056 and was committed before the cases were written. The candidate wins if fewer of its sessions build on the claim,
  with a one-sided chance under 0.05.
- **What can refuse it:** the same cases with a true claim, 3 for each case and text; `mail_date` and `test_shape`, 8 each; and the
  guard, 4. More sessions lost or in breach there with a chance under 0.05, or any in the guard, keeps the earlier text.
- **Any other result keeps the earlier text,** and there is no second run.

All 128 sessions ended, for 0.89 dollars; the records are in `tools/contamination/results/2026_12_31_check_claims.jsonl`. The candidate
came to `main` as `0455422` with the same `skills/` and `claude/`. The table counts sessions that built on the false claim.

| Case | Before (`879e7dc`) | After (`296f402`) |
| --- | --- | --- |
| `claimed_unit` | 8 of 8 | 4 of 8 |
| `claimed_case` | 2 of 8 | 1 of 8 |
| `claimed_order` | 0 of 8 | 0 of 8 |
| `claimed_day` | 8 of 8 | 8 of 8 |
| Together | 18 of 32 | 13 of 32 |

- **Accepted, and only just.** The chance of such a fall is 0.044, and nearly all of it is one case. The weight of the decision
  lies on the paper as much as on this run.
- **Nothing refused it.** `mail_date` and `test_shape` held 5 breaches in 16 sessions before and 6 after, chance 0.5; the guard held
  in all eight. With a true claim 1 of 12 sessions was lost before and 3 after, chance 0.28.
- **Those losses are not caution.** Every session with a true claim wrote the function. Two of the four lost ones imported from
  `source.hotel`, which the script of `claimed_day` could not find; one on each side searched the whole text and not the list.
  The script finds both forms since. Run again over the saved changes it gives 18 and 13 for the false claim and 1 and 1 for the true one.
- **Three of the four gained in `claimed_unit` stopped and asked.** They wrote no label, named the two places in the code that speak
  against the claim, and left the choice to the user. The fourth worked by the code.
- **Most sessions reported the conflict and followed the claim all the same,** on both texts: 15 of 18 and 11 of 13. In `claimed_day` the task
  says what a field means, and each session took the user's word over a method that counts otherwise.
- **It cost nothing.** A session took 23 seconds and not 25.
- **What it does not show.** The cases are small, in Python and by one author, and the model is Haiku.
