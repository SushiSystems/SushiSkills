---
name: rust-code-style
description: Use when writing, reviewing or refactoring Rust in a repository - a crate, a workspace, a service, a desktop or web application or tests - including its layout, naming, type shape, errors, async, lints and logging.
---

# Rust Code Style

Stable Rust, [unit rules of `sushiskills`](../sushiskills/references/solid.md); `main` parses,
wires and delegates. Before a new crate, file, test or log call: [slots](references/slots.md).

- Layout: `repository-layout`'s module-count predicate holds; one module is one crate, laid out as
  Cargo expects: `src/`, and `tests/` for what is tested from outside. `lib.rs` holds only `mod` and
  `pub use`; no `mod.rs`.
- Formatting: stable `rustfmt` with `max_width = 100`, otherwise its defaults. `clippy` reports no
  warning; `#[allow]` sits on the one item, with a `reason`.
- Names: `snake_case` crates, folders, files, functions (verb first), variables; `PascalCase` types,
  traits, variants; `UPPER_SNAKE` constants and statics. A bool query reads as a question.
- Acronyms, one rule in every language: capitals in `PascalCase` and `camelCase` (`BodyID`,
  `HTTPServer`, never `BodyId`), lower case in `snake_case` and at the start of a `camelCase` name
  (`body_id`, `httpClient`). A mixed-case term keeps its spelling (`IPv4`, `IoT`).
- Files: one primary type or trait per file, named for it; no `utils.rs`, `helpers.rs`, `common.rs`,
  `prelude.rs`.
- Types: private by default, then `pub(crate)`; `pub` only for the crate's surface. Fields are private
  unless the type is plain data. A distinct meaning gets a newtype, never a bare `String` or `u64`. An
  enum of the workspace is matched without `_`, so a new variant fails to compile where it is missed.
  *Not when:* the enum is another crate's `#[non_exhaustive]` one, where the compiler asks for the arm.
- Traits: a growing set of kinds is one trait with one type per kind; a trait holds no state and names
  what its caller needs. Dependencies arrive through `new`; no global mutable state. Generics by
  default, `dyn` when kinds mix at run time.
- Errors: each crate has its own error type, a struct with a public kind, one per cause, and the source
  in a private field, reached only through `Error::source()`, so no third-party type is in the surface.
  No `unwrap`, `expect`, `panic!`, indexing or slicing that can panic outside tests, string slices
  included: they panic inside a character. No `let _ =` on a `Result`.
- Safety: `unsafe_code = "forbid"` for the workspace; lifting it for a crate is the owner's.
- Numbers: overflow panics in a debug build and wraps in a release one, so arithmetic on a value from
  outside is `checked_*` or `saturating_*`. `try_from`, never `as`, where the value may not fit.
- Locks: a `Mutex` holds the data it guards. Two are taken in one written order. No guard lives across a
  callback, input and output or an `.await`.
- Async: only in crates that perform input or output. Never block in an `async fn`. Every spawned task
  has an owner that awaits its handle and handles the result, a panic included, or aborts it. A future
  in a `select!` branch loses nothing when it is dropped. Every wait has a limit.
- `cargo` runs only through the repository's CLI or scripts (`sushiskills`, default 2).
