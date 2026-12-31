---
name: logging
description: Use when adding, reviewing or removing a log call, a log category, a log level, a sink or a logger, or when handling an error or a fallback that might need to be recorded, in a repository.
---

# Logging

A log lets a reader reconstruct how a failure happened without a debugger. How a logger is taken and
called is the `Logging` slot of the language's pack; what a call must say is here.

## Shape

- **Logger:** one per process, shared by every library in it. Only the logger writes a record. A plug-in
  a host may load twice sends its records to the host's logger.
- **Front:** what a project adds to the logger: its name, its level variable, its categories and its
  calls. It holds no queue, thread or sink, and re-exports nothing of the logger.
- **Category:** one per module, named for the module's folder. A module logs only under its own.
- **Call:** a constant message and the values as arguments, never one built text.

## Levels and gates

`TRACE` flow, `DEBUG` state at a decision, `INFO` lifecycle event, `WARN` recovered or
fell back, `ERROR` operation failed, `FATAL` cannot continue, `OFF` a setting.
Default `WARN`. `FATAL` and `ERROR` are never compiled out. A call below the level formats nothing.

- `<PREFIX>_LOG_LEVEL` sets one project's levels.
- A record is one line. The logger, or the formatter the entry point sets, replaces line breaks and control
  characters in a message, so text from outside cannot forge a second record.
- The default sink is stderr, never stdout, which belongs to a command's output.
- A sink never logs or sets the sink, level or mode.
- A library adds no sink. The entry point sets it, and connects a host's logging system before the first
  log call.

## What is logged

An event or decision: a long-lived object's state change, a refused request, a fallback, a
resource limit, every failure status made at a boundary. Every `WARN`, `ERROR` and `FATAL` says
in one line what happened, the values, what the program does now.

Never: anything per frame, element or sample, at any level: log the pass and its count; function entry
and exit; secrets, credentials, personal data; prose paragraphs.

## Errors and fallbacks

A failure is logged once, where it is made into a status at a boundary, at `ERROR`. A caller forwards the
status and logs nothing. The one that recovers from it logs the fallback at `WARN`. An empty `catch` or
`except: pass` is forbidden. A helper that throws logs nothing.

Levels, gates and mistakes: [shape](references/shape.md). Sinks, hosts and settings:
[runtime](references/runtime.md).
