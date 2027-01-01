---
name: typescript-code-style
description: Use when writing, reviewing or refactoring TypeScript in a repository - a web application, a package, a service or tests - including its layout, formatter, compiler settings, naming, class shape, promises, errors and logging.
---

# TypeScript Code Style

[Unit rules of `sushiskills`](../sushiskills/references/solid.md); an entry point wires and delegates.
Before a new package, file, test or log call: [slots](references/slots.md).

- Layout: `repository-layout`'s module-count predicate holds. `source/index.ts` re-exports the public
  surface only. Import another module by its package name, never by a relative path into its `source/`.
- Formatting: the repository's one formatter decides, Prettier or Biome, with the opening brace on the
  line that starts the block. 4 spaces, 100 columns, double quotes, semicolons. Nobody formats by hand.
- Compiler: `strict` and `noUncheckedIndexedAccess`. No `any`, no `!` and no `as` that a type guard could
  replace.
- Names: `snake_case` files, folders; `@<organisation>/<kebab-case>` packages; `PascalCase` classes,
  interfaces, types, enums, members, components; `camelCase` functions (verb first), variables,
  parameters; `camelCase_` private members; `UPPER_SNAKE` constants. No `I` prefix, no default exports.
  *Not when:* a framework finds a file by its name or its default export.
- Acronyms, one rule in every language: capitals in `PascalCase` and `camelCase` (`BodyID`,
  `HTTPServer`, never `BodyId`), lower case in `snake_case` and at the start of a `camelCase` name
  (`body_id`, `httpClient`). A mixed-case term keeps its spelling (`IPv4`, `IoT`).
- Class, in this order: fields, constructor, public methods in the order a caller uses them, private
  methods. Dependencies via the constructor, no module-level mutable state; every member states
  visibility; `readonly` unless reassigned. Interfaces hold no implementation, each implementation its
  own class and file.
- Outside data is `unknown` until it is validated: the result of `JSON.parse`, a response body, a query
  string, a message, an environment variable. One schema or type guard at the boundary gives it its type.
- Promises: each is awaited, returned or handed to an owner that handles its failure; the linter's
  `no-floating-promises` holds this. Shared state is read again after an `await`, since other code ran in
  between. A request and a wait have a limit and take an `AbortSignal`. Whoever adds a listener or a
  timer removes it.
- Numbers: `number` is exact to 2^53, so an identifier from a database or a 64-bit field travels as a
  string or a `bigint`. Money is whole cents.
- Errors: an external failure returns a discriminated union with a status enum; `throw` only for
  programmer errors and at a boundary the framework requires; a caught error is `unknown`, and is
  converted or logged at its boundary; no empty `catch {}`.
- Outside text reaches a page through the framework's escaping, never as raw HTML.
- `npm`, `vitest` run only through the repository's CLI (`sushiskills`, default 2).
