---
name: cpp-code-style
description: Use when writing, reviewing or refactoring C++ in a repository - formatting, braces, naming, class shape, includes, ownership, threads, error handling, constants or macros.
---

# C++ Code Style

The standard is the one the repository's build declares; use nothing from a later one. Before a new
file, a test, an export or a log call: [slots](references/slots.md). Reviews:
[examples](references/examples.md).

- Formatting: `.clang-format` is authoritative: LLVM base, 4 spaces, 100 columns, Allman braces,
  pointers bind to the type. Single-statement body: braces optional, statement on its own
  line. Empty body: `{` and `}` on their own lines, a blank line between, never `{}`.
- Names: `snake_case` files, functions (verb first), locals, parameters, public fields;
  `PascalCase` namespaces, types, aliases, enumerators, template parameters; sized `enum class`;
  `Detail` internal namespace; `snake_case_` private members; `K_UPPER_SNAKE` constants;
  `<PREFIX>_UPPER_SNAKE` macros. A bool query reads as a question. No `I` prefix, `m_`, Hungarian notation or unexpandable
  abbreviations.
- Acronyms, one rule in every language: capitals in `PascalCase` and `camelCase` (`BodyID`,
  `HTTPServer`, never `BodyId`), lower case in `snake_case` and at the start of a `camelCase` name
  (`body_id`, `httpClient`). A mixed-case term keeps its spelling (`IPv4`, `IoT`). CMake names follow it too.
- Files: `#pragma once`; one primary type per header, definitions in `source/<same_name>.cpp`.
- Includes, grouped by hand, blank line between: own header, standard, third-party, other modules,
  this module; angle brackets, path per `repository-layout`. A header forward-declares a type of
  this organisation that it only names by pointer or reference (`build-throughput`, boundary 7). A
  `std` or third-party type has its header included: declaring it yourself is undefined or breaks
  with their next release.
- Umbrella headers serve consumers outside the repository. Nothing inside includes one, sibling
  module umbrellas included. *Not when:* the umbrella's own test, or an example of a consumer's first
  program. An umbrella only includes and serves one audience: callers and extenders (kernel
  templates, dispatch seams) get separate ones.
- Class: `public`, `protected`, `private`, data last; constructors, special members, methods in the
  order a caller uses them. One-argument constructors `explicit`. `const`, `noexcept` where they
  hold; `[[nodiscard]]` on results and statuses. Base class: virtual or protected destructor, else
  `final`. Interfaces abstract, no data. Dependencies via the constructor, no global or singleton.
- Ownership: rule of zero. A type that owns a resource declares all five special members; one that
  borrows, by reference or pointer, deletes its copies. No raw pointer owns. A view (`string_view`,
  `span`, an iterator) never outlives the call it was passed to unless the type says so. Whoever
  registers a callback states who ends it, and it never outlives what it captured.
- Threads: a mutex names what it guards. Two locks are taken in one written order. No lock is held
  across a wait, a callback or input and output. Each wait has a limit or a stop request.
- Errors: a caller's broken precondition is `<PREFIX>_ASSERT`, which a release build leaves out. A
  state the program cannot go on from is `_VERIFY` or `_FATAL`, which every build keeps. None of them
  checks outside input: an external failure is a `[[nodiscard]]` `enum class ...Status` or expected.
  Handle or forward every status; no empty `catch (...) {}` (`logging`); no `-1` or `nullptr`
  sentinel.
- Exceptions: convert third-party throws at the module boundary; none leaves a public function.
  *Not when:* the interface is specified by a standard that throws, or allocation failed, which is
  never converted. A constructor that can fail is private, behind a static function that returns the
  status.
- Numbers: signed overflow is undefined and unsigned wraps, so a size is checked before it is
  multiplied. No implicit narrowing: braces, or a cast that says why the value fits. No fast-math in a
  unit that tests for NaN or relies on the order of a sum.
- Outside text never becomes a format string or a command line, and no unbounded copy (`strcpy`,
  `sprintf`) writes it.
- Cheap types by value, others `const&`, sinks by value then moved; hot paths: `performance`.
- `cmake`, `ninja`, `ctest` run only through the repository's CLI (`sushiskills` default 2).
