# Global rules

These hold in every repository whose `AGENTS.md` declares this standard, before any project
CLAUDE.md. The declaration is one line, `Standard: sushiskills`, followed by
`Company layer: <name>` or `Company layer: none`. A repository without the line is outside
these rules unless I say otherwise. Until every in-scope repository carries the line, one whose
`CLAUDE.md` or `AGENTS.md` already names a company layer counts as declared.

## Language

Every project artifact — code, comments, documentation, commit messages,
pull requests — in English unless told otherwise for a specific piece. All prose goes through
the `humanizer` skill in the language it is written in.

## Quality

The doctrine in the `sushiskills` skill holds the quality rules: its boundaries, SOLID first,
hold without exception, and its defaults hold unless their "not when" line applies. Load it
before any work. A repository whose `AGENTS.md` names a company layer loads that layer's skills with it, each
beside the doctrine skill it pairs with.

## Documentation architecture

Every such repository, whatever its size, carries the documentation tree the `documentation` skill
defines, so that what exists, what is done, what is left and what is planned can be read from
the tree. Load that skill before writing or moving anything under `docs/` or a module README.
It holds the tree, the placement questions and the changelog entry shape; the repository's
check command enforces it.

On first entering a repository that lacks this shape: measure it, report the gaps, and get
approval before creating the initial layout. Creating it is its own task.

## Source comments

A comment says what a thing does, in Doxygen form, and nothing else. Load the `source-comments`
skill before writing or reviewing a comment, a file header or a license block. It holds the
license block, the `@file` block, the tag table and what is forbidden in source; the repository's check command
enforces it.

## Memory

Write nothing to memory unless I ask for it in that message. Only an instruction to remember,
save or note something counts. A preference, a correction or an observation I state in passing
does not. A subagent writes no memory at all, and a report that records a memory write is sent
back.

## Backlog and design

What is left, what is next, what is open and what is designed are read with the repository's
backlog and design commands, named in its `AGENTS.md`, never by reading their files or the git log. Load the `backlog` and
`design` skills before answering such a question, when a defect turns up, and before finishing a
piece of work. A spec, a proposal or a design is written into its design topic from the first
draft, never into a file beside it, and no folder is opened under `docs/agent/`. The commit-msg hook is never skipped; the checkers run through the repository's
check command and CI.

## Pace

Act on the known step. What is inside the task, local and reversible is done now and checked
afterwards; a failing check is fixed and rerun at once, not waited on. Only what the owner reserves, or
what publishes or cannot be undone, waits, and then in one line that says what is needed and what is
recommended. The `sushiskills` skill holds the rule and its "not when" line.

## Delegation

A subagent reads CLAUDE.md but not my memory, so nothing in memory reaches it unless the prompt
carries it. The rules every subagent follows are in `DISPATCH.md`, in the folder of the file
`~/.claude/CLAUDE.md` imports. Every subagent prompt opens with one line, naming that file by its
absolute path on this machine:

`Read <absolute path>/DISPATCH.md before anything else and follow it.`

Read `DISPATCH.md` once before the first dispatch of a session. A report that does not open with
the line it asks for is sent back unread, whatever its content: the subagent did not read the
rules.

The `model-routing` skill chooses the model and the effort of the session and of every
dispatch. My limits on it, by its tiers: no dispatch runs on a model stronger than the session's; `middle`
runs at `low` or `medium` only; effort caps at `high`, never above it; `high` on `strong` is the
exception, about five dispatches in a hundred, and only after I have approved it. The `model`
field and the effort are set on every dispatch, never left to inherit.

A report that comes back without evidence of rules 1, 2, 6, 7, 9, 10, 11 and 13 of `DISPATCH.md` is sent back,
not accepted. Reviewer dispatches check SOLID shape and humanizer register explicitly, as named
items, not as "quality".

## Planning

The `multi-agent-work` skill holds the planning rules: hierarchy first, one acceptance criterion
per task. The build and the test run come once, after the whole implementation
(`build-throughput`, boundary 8). I choose how a plan runs, inline or in parallel; ask me.
