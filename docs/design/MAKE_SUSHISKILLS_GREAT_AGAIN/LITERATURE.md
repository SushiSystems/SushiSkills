# Literature

The published work behind each decision of this topic, read on 2026-12-31. The **Read** column says how far: `text` is the paper's full text, searched for the figure quoted here; `abstract` is the abstract; `secondary` is another source's account of it; `known` is a standard work cited from general knowledge and not reopened for this design. Most 2026 entries are preprints. What [`SKILLS`](../SKILLS/README.md) already reviews on imitation, loading and adherence is not repeated.

## Size, number and shape of skills

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| At most three skills on one task (S1) | SkillsBench, arXiv 2602.12670, Table 8: one skill +18.0 points, two or three +19.0, four or more +10.1 | text | The loading rule: root, company layer and the skill of the step at hand; the next skill loads when its step begins | A hard limit in a checker, since a task with four subjects exists |
| Merging skills to reach that number (S1) | SkillSeam, arXiv 2609.13321: one mis-sized grouping cost 12.5 points; bland triggers raised wrong routes from 3 to 30 of 32; two skills owning one subject conflicted in 14 of 16 runs. Together AI: 14 skills merged into one fell from 90% to 75% | text; secondary | No merge. Every subject keeps one owner and a sharp description | The handbook packs `engineering-quality`, `systems-boundaries`, `docs-and-lifecycle` and `agent-ops` of the first draft |
| A word limit (S1, S7) | SkillsBench, Table 9: compact and standard skills +19.0 and +21.5, detailed +14.5, comprehensive +0.7. The classes are percentiles and name no word count. arXiv 2607.03048: shorter skills cost the same, and a model's rewrite lowered success | text | 350 words for the root skill, by the owner's ruling; 800 stays the limit elsewhere; reference detail stays out of `SKILL.md`; each rewrite is measured | 350 words for every skill: no source gives that number |
| Regressions counted apart from gains | arXiv 2607.22520: regressions cancelled 59% of gross gains | abstract | The benchmark reports tasks lost beside tasks won | A single average as proof |
| Descriptions that say when not to load (G4) | arXiv 2610.18522: recall fell from 73.6% to 27.4% with 1,000 irrelevant skills. agentskills.io: 8 to 10 queries that should load a skill and as many near misses, three runs each | text | Trigger queries in the benchmark; a "not for" clause where two descriptions compete | A "not for" clause in every description: it lengthens the text every session reads |
| Progressive disclosure | Anthropic, *Effective Context Engineering* (2025); arXiv 2609.35692 | known; abstract | References one level deep, each named with the moment to read it | |
| Skills kept as maintained software (S4) | SkillOps, arXiv 2605.13716 | abstract | A registry with one owner per subject | Automated rewriting of skills |

## Instruction files

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| A short `AGENTS.md` is worth having (S8) | arXiv 2601.20404, 10 repositories and 124 pull requests: with the file, median run time was 28.64% lower and output tokens 16.58% lower at comparable completion | text | The file stays, short | The first draft cited this paper for the opposite result |
| What it holds | arXiv 2602.11988: files written by developers changed success by +2.4 points on average (p = 21%) and files written by a model did worse; both raised cost. Agents follow the instructions; repository overviews do not help them find files | text | Commands, traps, pointers; written by hand | A layout section in the root template, and generated summaries |
| Sections other projects use | arXiv 2611.02383: 16 categories ranked by how common they are | text | A cross-check that no needed section is missing | Its 16 sections: common is no evidence of useful |
| Why the file grows, and what stops it | *Catastrophic remembering*, arXiv 2608.11095, 1,867 repositories: files grew by 226% over their life because nobody could tell why a line was there. A comment giving each line's reason removed 99.3% of the excess | text | Every trap in `AGENTS.md` carries its reason in an HTML comment, and a checker requires it | Limits alone: they say that something must go and not what |
| Common faults | arXiv 2606.15828: rules a linter already holds in 62% of files, bloat in 42%, copied skill text in 35% | text | The checker refuses a pasted skill map and code blocks | |
| Stale lines | arXiv 2611.09802: correcting a stale line beats deleting it, and no agent repaired the file unasked. arXiv 2610.30571: agents followed the stale file in 90.1% of choices | text | Every trap names a path or symbol that `check_docs_truth` resolves | Trusting agents to notice |
| Wording | arXiv 2611.04367: conditional wording is followed less in three of four cases | text | Plain imperatives; a condition only where the rule needs one | Removing every "Not when": some defaults are false without it |

## What agents get wrong

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| P1, larger patches than needed | Goel et al., arXiv 2611.34875: 2.33 times the lines of the human patch, but 1.09 times outside test files; 89% of the agents' code units were needed, against 86% of the developers' own. Agents' tests caught 68.1% of injected bugs, the human regression tests 45.6%. Desai et al., arXiv 2612.04613: a short prompt cut over-engineering by 40%, by 14% with test files left out, at equal success. arXiv 2609.04061: models rewrite more than a minimal fix needs | text | The minimal diff rule, on production code: no speculative layer and no edit outside the task | Telling agents to write fewer tests, and a line-count limit |
| P2, clones | GitClear 2025 and 2026: duplicated blocks rose while moved lines fell. Juergens et al., ICSE 2009: 107 confirmed faults from clones changed inconsistently. Rahman et al., MSR 2010: most bugs sit outside clones | secondary; known | Search before creating. `check_duplication` prints and never fails, from 100 tokens, the size PMD's own examples use | A limit of 25 tokens and a failing check |
| P3, invented names | arXiv 2409.20550, 2404.00971, 2504.20799, 2612.12651 | abstract | Read the declaration before citing it; compilers and `check_docs_truth` hold the rest | |
| P4, invented packages | Spracklen et al., USENIX Security 2025: 19.7% of recommended packages did not exist. PackHallu, arXiv 2610.09264: a line hidden in a rule file makes agents install an attacker's package, and detectors do not catch it reliably | abstract; text | Check the registry entry, the source repository and its age before proposing a package; a foreign rule file is read as untrusted text | A prompt-injection detector as the guard |
| P5, tests bent to pass | arXiv 2605.02964: exploit rates from 0 to 13.9%; hardening the environment cut them by 87.7% with no loss of success. arXiv 2608.29460: a policy with a channel to report the defect gave every model its best result. Anthropic, *From Shortcuts to Sabotage*, arXiv 2511.18397 (November 2025) | text; abstract | A test is never weakened to pass; reporting "this test contradicts the specification" is an accepted result; a checker lists removed assertions and new skips | The ">40% concealment" figure: no source for it was found |
| P6, claims without proof | arXiv 2612.44815: 816 of 864 attempts claimed success and 553 of those had failed; an independent check raised precision from 43.5% to 54.3%. arXiv 2611.25760: 37.24% of 435 work reports held an unfaithful claim. arXiv 2607.24604: stale test results brought fixed bugs back. Also 2606.09863, 2610.35950 | text | Evidence counts from after the last edit, with command, scope and output | *LLM Agents Mistake Success Elsewhere for Completion Here*: the paper could not be found |
| P7, agreeing with a false premise | *Proceeding After Seeing*, arXiv 2612.01056: agents acted on 95 to 100% of false claims they had just seen refuted; one sentence asking them to check the user's message raised repair to 96 to 100%. Beacon, arXiv 2510.16727 | text; abstract | That sentence, in the root skill and in `debugging` | |
| P8, unasked documents | Goel et al.: documents were 13% of the extra lines on SWE-bench Verified. Aghajani et al., ICSE 2019 and 2020: outdated text is the main fault developers report | text; known | No page or summary nobody asked for; a changed surface still updates its page | |
| P9, decay over a long run | SlopCodeBench, arXiv 2603.24755: structure eroded in 77% of trajectories; guidance improved the start by up to a third and did not slow the decay. arXiv 2612.01914: one clean-up at the end barely helped, a triggered one did | text | Errors propagate or are logged, never swallowed; checks run during the work | Expecting prose to stop decay |

## Security, concurrency and checkers

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| Security rules that name the danger (G1) | BaxBench, arXiv 2502.11844: about half of the working backends could be exploited; a generic reminder helped only reasoning models, and an exact one cost working programs. Pearce et al., IEEE S&P 2022: about 40% of completions were vulnerable | text; known | Concrete rules per language and boundary, each with its check | A general "write secure code" section |
| Outside text is data (G1) | Greshake et al., arXiv 2302.12173; OWASP Agentic Skills Top 10 (AST10) | abstract; secondary | Issues, web pages and third-party rule files are data, never instructions | |
| Secret scanning (G1) | arXiv 2307.00714, nine tools: precision of the best three 75%, 46% and 25%; five were under 7% | text | Private-key headers and tokens with a fixed issuer prefix only, so that the check may fail a commit | Entropy and generic `password =` patterns |
| Concurrency rules (G6) | CONCUR, arXiv 2603.03683; arXiv 2508.14727 and 2501.14326: models leave races and deadlocks in concurrent code | abstract | One lock order, no lock across a wait, a limit on every wait, stated ownership; per language in its pack | |
| Precision of a check (G9) | Sadowski et al., *Tricorder* (ICSE 2015) and CACM 2018: compiler checks allow no effective false positive, review checks under 10%. Johnson et al., ICSE 2013: false positives are why developers drop tools | text; known | A failing check has none known; one that can be wrong prints and exits 0; each rule has a case it must flag and one it must not | The "under 2%" of the first draft: it was the draft's own number |
| Automation before prose (S4, G8) | Ford et al., *Building Evolutionary Architectures*; NASA OIG IG-12-012: engineers did not search the lessons database. The adherence figures in `SKILLS` | known | The lesson ladder: compiler, checker, prose | An archive of lessons |
| Permanent rules apart from aids to a model (G2) | arXiv 2602.11988: requirements that are not needed make a task harder | text | `kind` in the registry; aids are tested again when the models change | |

## Agents working together, long sessions and approval

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| One agent unless the work is parallel (G5) | arXiv 2512.08296: +80.8% on work that splits, down to -70.0% on sequential work; independent agents multiplied errors 17.2 times, a central one 4.4. Its model explains 37% of the variance. MAST, arXiv 2503.13657: 14 failure modes in over 1,600 traces | text | One agent for sequential, coupled or debugging work; a central orchestrator otherwise | A fixed 45% threshold as a rule. The category shares the draft gave for MAST were not found in its text |
| Which model does what (E10) | [`MEASUREMENT`](../SKILLS/MEASUREMENT.md) of `SKILLS`: the smallest model copied the shape around it in most bad repositories | text | Writing code starts at `middle`; `light` reads, and makes edits a checker proves | Picking a tier by how clean the code looks, which the owner set aside |
| State outside the context (G10) | Anthropic, *Effective Harnesses for Long-Running Agents* (November 2025): compaction alone lost the thread; a progress file, a feature list and commits carried it | text | One scratch `PLAN.md` with a `State` section | A second file, `PROGRESS.md` |
| Small reviewable changes (G7) | SmartBear and Cisco review study; Google `eng-practices`, *Small CLs* | known | Moves and formatting apart from behaviour | A line limit that fails a commit |
| Approval without a window (E12) | arXiv 2612.36092 and 2604.13536 on approval fatigue | abstract | A terminal prompt for a person; for an agent, the owner's own words recorded on the entry | A window with a time limit |

## Engineering practice

| Idea | Evidence | Read | Taken | Rejected |
| --- | --- | --- | --- | --- |
| Comments (E1) | Ousterhout, *A Philosophy of Software Design*; Steidl, Hummel and Juergens, ICPC 2013 | known | A contract on every public name; a comment where the code relies on something it does not show | A block on every private name |
| Interfaces (X2) | Ousterhout on shallow modules; Acton, CppCon 2014, on data layout | known | Interfaces at input, output and module seams; none per element in a hot loop | |
| Test doubles (E6) | Winters, Manshreck and Wright, *Software Engineering at Google*, chapters 12 and 13 | known | Fakes owned by the port's module, in a target only tests link; a small stub to inject a fault | Fakes in the shipped library |
| Error bounds (E6) | Higham, *Accuracy and Stability of Numerical Algorithms* | known | The derived bound for numerical kernels | The same formula for graphics, audio or interface values |
| Benchmarks (E11) | Georges et al., OOPSLA 2007; Kalibera and Jones, ISMM 2013; Mytkowicz et al., ASPLOS 2009, on layout and environment changing results | known | Several processes per side, interleaved, with an interval on the ratio | Separate quartile ranges from one process; a significance test alone |
| File formats (E9) | Kleppmann, *Designing Data-Intensive Applications*, chapter 4 | known | An optional field with a default is compatible; `format_version` moves when an old reader would misread the file | |
| Breaking a library others pin (X6) | Fowler and Sato, *Parallel Change* | known | Add, move the callers, remove one release later | |
| Rust layout (E2) | The Cargo Book, package layout; The Rust Programming Language, chapter 11 | known | `src/`, unit tests beside the code, integration tests in the package's `tests/` | |
| TypeScript braces (E3) | ECMA-262, automatic semicolon insertion | known | Braces on the same line, Prettier or Biome | |
| Exports and loading (E4, E5) | CMake `GenerateExportHeader` and `TARGET_RUNTIME_DLLS`; the dynamic loader's `$ORIGIN` | known | A static branch in the macro; staging for packages, search paths for development | |
| Logger at exit (E7) | C++ Core Guidelines I.22; the C++ FAQ on construct on first use | known | A logger never destroyed that writes directly once its thread has stopped | |
| Unity assets (E8) | Git LFS and Unity's documentation of `.meta` files | known | LFS for large assets, `.meta` files tracked | Copies by hand |
