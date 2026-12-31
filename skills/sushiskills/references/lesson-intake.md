# How a lesson becomes a rule

Read this when something went wrong and a rule should keep it from happening again. The answer is rarely
new text: ask first what failed.

| What happened | What to do |
| --- | --- |
| The skill existed and was not loaded | Correct its description, in the words the situation shows |
| It was loaded and ignored | Make it a check, or make it shorter |
| The rule was wrong or stale | Correct or delete it |
| No rule covered it | Add one, as below |

1. **Write five lines:** what went wrong, the cause, the rule in one testable sentence, where it holds, and
   an example that looks right and is wrong.
2. **Take the first of these that works:** a compiler or linter setting, which needs no text; a rule of a
   checker, which needs one line; prose, for what no tool can judge.
3. **Put it in one place.** A rule for every repository goes in the skill that owns its subject and
   deletes what it replaces, in one commit. What is true of one repository, and cannot be seen in its
   code, is a trap in its `AGENTS.md`, with what failed, why, and how it ended.
4. **Run the check command.**

A skill is changed where the skills are kept, never in a copy. In a repository that only holds a copy, say
the five lines in the report.
