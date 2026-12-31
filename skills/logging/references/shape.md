# Logging: levels, gates, what is logged and mistakes

Read this when you pick a level, check what may be logged, or review log calls. The rules are in
`../SKILL.md`; the calls themselves are in the `Logging` slot of the language's pack.

## Levels

A record passes at or above its category's level, which is `WARN` unless something sets it.

| Level | Records | Example |
| --- | --- | --- |
| `TRACE` | Step-by-step flow, for finding the cause of one bug | One graph pass and the 812 nodes it visited |
| `DEBUG` | Internal state at a decision point | Chosen memory tier and its size |
| `INFO` | A lifecycle event an operator cares about | Device opened, world loaded, 1842 assets cooked |
| `WARN` | The program recovered or fell back; the result may differ | Share refused, falling back to a host copy |
| `ERROR` | An operation failed; the caller sees a failure status | Asset file unreadable |
| `FATAL` | The process cannot continue; written just before it ends | Device lost with no recovery path |
| `OFF` | Nothing; a setting, never a call | |

## Two gates

Where a language has both, each runs before a call's arguments are evaluated.

1. **Compile time.** Each translation unit's ceiling is `ERROR` when `<PREFIX>_ENABLE_LOGGING`
   is 0, `DEBUG` in a release build, `TRACE` otherwise. A call past it compiles to nothing.
2. **Run time.** Each category's level is one atomic. A call past it costs one relaxed load and a
   branch.

A language with the second gate alone still evaluates the arguments, so a costly one is guarded by a
question to the logger.

## What is logged

Examples of what the rules in `../SKILL.md` ask for:

- a state change such as opened, closed or lost;
- a request refused, and why;
- a fallback taken, and to what.

| Forbidden | Instead |
| --- | --- |
| Per frame, element or sample | One record per pass with its count, or a counter reported once per interval |
| Entry and exit of functions | Nothing; use a profiler |
| Secrets, credentials, personal data | Nothing |
| Prose paragraphs | One line; details in the values |

## Common mistakes

| Mistake | Fix |
| --- | --- |
| A message that says only "failed" | Name the operation, the input and the consequence |
| `INFO` inside the frame loop | A counter plus one `INFO` per interval |
| The same failure logged by the helper, its caller and the entry point | One record, where the status is made |
| A module logging under another module's category | Declare the module's own category |
| Printing to stdout in library code | The logger |
| A call on the logging system's root logger | The module's own logger |
| A value pasted into the message | A constant message and the value as an argument |
