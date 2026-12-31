# Skills

**Status:** Open — the measurement is built and ran last on 2026-12-31; a further run waits for the owner
**About:** How an agent is given the owner's engineering judgement: which rules reach it, when, in what form, and how each is proven to help.
**Modules:** none

## Problem

An agent reads a project before it changes it, and what it reads becomes its model of how work is
done here. If the project holds bad work, the agent produces more of it. One agent puts benchmark
numbers in an architecture page and the next copies the habit. One agent builds its own test
system because it missed the skill, and the next writes its tests the same way.

The root: **a repository shows that something exists and does not show whether it was meant.** A
decision and an accident look the same, and the agent settles the doubt by imitation. Its output is
then evidence for the next agent.

**Contamination** is work that goes against the engineering the skills define (the owner, 2026-12-27). It
applies to code, pages, decisions and reasoning alike. How common a breach is in a project does not make it
right; only the owner's written exception does.

Six conditions make it worse.

| Id | Condition | Evidence |
| --- | --- | --- |
| C1 | The right skill is not loaded | With 100 irrelevant skills added, recall of the right one fell 16 to 25 points [3] |
| C2 | Too many skills are loaded for one job | Two or three skills gained 19.0 points, four or more 10.1; exhaustive text 0.7 [4] |
| C3 | Process rules are skipped | Four models followed 38 to 52% of them [5] |
| C4 | Conditional rules are followed less | Claude Opus 5: 78% for a direct rule, 64% for a conditional one [6] |
| C5 | A wrong lesson persists in memory | A stored error is copied into later runs and stored again [7][8] |
| C6 | Instructions do not stop decay | Quality prompts improved the starting point, not the rate of decay [9] |

This repository on 2026-12-27: 40 skills with about 9,750 characters of descriptions and 42 "Not
when" lines. By the skill map, writing one C++ test in a Sushi repository calls for about seven:
`sushiskills`, `sushisystems-specific`, `testing`, `sushisystems-testing`, `cpp-code-style`,
`source-comments` and `sushisystems-licence`. No rule says whether existing code or a skill wins
when they disagree.

## Solution

The owner, 2026-12-27:

- The goal is an agent whose engineering and reasoning are not moved by wrong data in a project. The
  corrections found in the owner's old sessions are evidence of the problem and test data, never the goal,
  and no rule is written for one of them.
- The system works in any harness. Nothing in it depends on a feature of one.
- The problem is solved at its root. The cases above are examples to reason from, not a list to fix.
- Modules and their tests differ and must be free to. No shared form is imposed on them.
- No hook is used for this.
- A skill points the way; it cannot hand over intelligence. The agent mostly knows the way already.
- One topic, SKILLS, holds the whole subject. Existing skills may be retired and replaced by short
  new ones.

### How the work is run

The owner found these six worth keeping, 2026-12-27.

1. **An order of authority, always in context:** the task, the module's decision, the skill, the
   existing code. Existing code proves behaviour and does not approve form. Code outside the task
   is not converted.
2. **Intent per module:** a few lines saying what is deliberate, what is accidental and what is
   unknown.
3. **At most three skills per job,** reached by loading one skill a step and never by merging skills (the owner,
   2026-12-31), holding cues and contrasts ("this looks right and is wrong,
   because") taken from the owner's real corrections.
4. **A task is told by its intent:** purpose, end state, unwanted result, limits.
5. **A short finish list made for the job.** What a program can measure goes to the check command.
6. **Cleaning while the work goes on,** not once at the end.

### What keeps wrong data out of the reasoning

Three mechanisms, each measured alone before any are joined.

1. **Say what a source can prove.** Code proves behaviour, interfaces and limits. What the work should look
   like comes from the skills, what to do from the task, and what belongs where from the module's intent.
   "The code here does it this way" is no reason: a reason has to hold if that code did not exist. When
   sources disagree, the agent names the conflict and does not follow the majority.
2. **Turn the order of reasoning round.** A short solution comes first, from the task, the intent and the
   skills. The code is read after it, and corrects it with facts only: "three callers use this interface",
   never "the others do it this way". No study was found that tests this order.
3. **Judge in a session that did not write.** A fresh session gets the task and the change, compares the change
   with the skills rule by rule and corrects it. It may see the whole project: hiding the bad code gave no gain
   and broke a caller. Two sessions and the files between them are enough, so it works in any harness.

Measured on Haiku, the third is the only one that clearly helped ([MEASUREMENT.md](MEASUREMENT.md)). The owner
withdrew it for the time it costs.

The definition and its wording are separate. Wording is shortened, merged and retired freely; a rule of the
definition goes only with the owner's approval.

## Literature review

Read on 2026-12-27. Most entries are preprints. Entries marked † are known from a secondary source
only.

**Imitation**

- [1] arXiv 2610.38244, 5,625 trials. Agents followed repository precedent against their own default
  in 359 of 360 trials; that stage told them to follow existing conventions. Three examples beside
  the change gave 96% adoption, three in a sibling resource 4%. With all code pointing the other
  way, a written rule that states its priority won 59 of 60 trials, a code example alone 38, no
  guidance 0. Taken: the order of authority. Rejected: approved example files as the main tool.
- [2] arXiv 2610.30571. Agents followed a stale instruction file over the code in 90.1% of choices.
  One agent rewrote existing code to match in 20 of 80 runs, and tests then failed in 17. Taken: a
  rule outranks code, so a stale rule is dangerous, and the order of authority must forbid
  conversion outside the task.
- arXiv 2610.37332 captured the instructions Claude Code 2.1.243 sends. They include "Write code that
  reads like the surrounding code". The harness itself can ask for imitation.
- OpenAI, "Harness engineering", 2026-02-11. A repository of a million agent-written lines drifted
  because the agent copied uneven patterns. A weekly manual cleanup did not scale; small rules and
  recurring cleaning did. Large instruction files failed.

**Loading and size of skills**

- [3] arXiv 2610.18522. Hiding only the descriptions of irrelevant skills restored most loading.
  Asking the agent to plan its skill use helped less than narrowing the list beforehand.
- [4] arXiv 2602.12670. Curated skills gained 16.6 points on average. Skills the agent wrote for
  itself scored below no skill. Skills hurt when they prescribed one heavy procedure with no limits
  on where it applies.
- arXiv 2607.22520. Skills also cause regressions: a description changes behaviour without being
  loaded, a procedure overrides what the agent reads in its input, and a procedure suppresses the
  agent's own checks. The best skills regressed less rather than gaining more. Taken: gains and
  regressions are counted separately, and a card spends its lines on grounding and verification.
- arXiv 2607.03048. Skills up to 54% shorter did not lower cost. A model's rewrite lowered success
  from 42.5% to between 29.2% and 37.5% on the small model; keeping original sentences did not.
  Taken: shortening is for adherence, never for cost, and a rewrite is tested.
- arXiv 2603.29919. Moving non-actionable text out of the skill body raised quality by 2.8%.
- † Together AI merged 14 skills into one and its pass rate fell from 90% to 75%. Taken: a merge
  ships only when it beats what it replaces.

**Adherence**

- [5] arXiv 2612.12229. Passing tests said nothing about whether process rules were followed.
- [6] arXiv 2611.04367. Three of four combinations showed the penalty for conditional wording. Adding
  a reason made no consistent difference. One policy was tested.
- arXiv 2603.00822. Rules turned into checks with immediate feedback reached 88.3% compliance, the
  same rules as text 67.0%.
- ArchUnitTS agent study, 2026-12-06, 480 tickets. Without rules 6.3% of tickets broke the
  architecture. Tests brought that to 0, and so did the same rules as text. Agents ran the tests
  themselves and fixed the design. Taken: a check is the guarantee, text is the tendency.
- arXiv 2607.17937, one small task. A detailed external list passed 10 of 10 runs, a general "check
  yourself" 5 of 10.
- arXiv 2611.05094. In a gated workflow the weak point was the agent that judged its own checks.
- arXiv 2603.12123. A second review helped in a fresh session (F1 28.6%) more than in the same one
  (21.7%). It did not beat a single self-review significantly.
- arXiv 2605.06445. Agents lost 27 points on average as structural requirements piled up.

**Experience**

- [7] arXiv 2505.16067. Agents repeat retrieved experience, errors included. Strict selection of what
  is stored helps.
- [8] arXiv 2610.27406. A wrong rule shapes runs, and new rules drawn from those runs repeat it, even
  after the first is deleted. Keeping raw records and deriving guidance per task did better.
- arXiv 2611.25429. Labelling each instruction as followed, not followed or not reached separates a
  wrong rule from an ignored one. Taken: the measurement records whether the skill was loaded beside each breach.
- arXiv 2607.13091. Accepted review comments kept as rules did not recur in 11 sessions. No control
  group.
- arXiv 2609.00453. Files built from an expert's writing gave knowledge; transfer of judgement was
  not shown. arXiv 2603.18507: an expert persona lowered coding scores. Rejected: "you are an
  expert".
- † Klein, recognition-primed decisions: an expert recognises which cues matter. † Schwartz and
  Bransford, 1998: comparing contrasting cases prepares a learner for the rule. Taken: cues and
  contrasts on a card.

**Decay**

- [9] arXiv 2603.24755. Decay rose in 77% of trajectories.
- arXiv 2612.01914. One cleanup at the end barely helped. Cleaning triggered by a monitor reduced
  decay most.
- arXiv 2611.30350. All seven models caused regressions while removing obsolete code.
- arXiv 2610.38977. Only 1 of 66 quality techniques beat plain resampling, and a single automatic
  quality measure gets gamed. Taken: nothing here is adopted without a baseline, and a metric
  triggers work but is never the goal.

**Limits of this evidence.** Precedence was measured on narrow choices such as how an identifier is
written. That it also holds for judgement, such as what belongs in an architecture page, is our
inference.

## Design

### The measurement

Method, cases and results: [MEASUREMENT.md](MEASUREMENT.md). The runs on the root skill: [ROOT_SKILL_RUNS.md](ROOT_SKILL_RUNS.md).

### Set aside

- Hooks on tool calls: the owner's ruling.
- Approved example files as the main tool, and one form for every module: see [1] and the owner's
  ruling.
- Deciding before reading the code: no direct evidence was found.
- A review session after each piece of work, and a check that runs while an agent works: the owner's ruling, for the
  time they cost.
- A model tier picked by how clean the code looks, and nine skills in place of forty: the owner's ruling.
- One large skill for everything: exhaustive text gained 0.7 points [4].

## Phases

| Id | Phase | State |
| --- | --- | --- |
| 1 | The measurement: paired good and bad repositories, breaches counted against the skills, a baseline on two harnesses | built |
| 2 | The owner rules on the conflicts in the definition, and the skills are corrected | built |

## Open questions

- `DOCTRINE_SPLIT` owns `skills` and `claude`. Do they move to this topic when that one ships?
