# Documentation style guide

Prose in this repository follows the `humanizer` skill, in the language it is written in. Where
a document goes follows the `documentation` skill. Neither is restated here.

## Skill files

- `SKILL.md` opens with front matter: `name`, equal to the folder name, and `description`,
  which says what the skill does and when to load it.
- A skill states rules as tables and short lists. A paragraph explains only what a table cannot.
- Examples are in fenced blocks and show the rule being kept; a bad example appears only beside
  its good one.
- A skill has an `## Excuses` section, at its end or in a file under `references/`, when a stated excuse
  reliably precedes breaking one of its rules. The section lists each excuse in quotation marks. Where the excuses answer to different rules, `→` and the
  action the rule requires follow each.

## Words

English, British spelling in prose ("licence" the noun, "organisation"). Identifiers keep the
spelling the code uses, such as `license` in a checker constant.
