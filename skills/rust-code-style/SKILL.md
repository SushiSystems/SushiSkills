---
name: rust-code-style
description: Use when writing, reviewing or refactoring Rust in a repository - a crate, a workspace, a service, a desktop or web application or tests - including its layout, naming, type shape, errors, async and logging.
---

# Rust Code Style

Stable Rust, [unit rules of `sushiskills`](../sushiskills/references/solid.md); `main` parses,
wires and delegates. Layouts, manifests, examples: [rules](references/rules.md).

- Layout: `repository-layout`'s module-count predicate holds; one module is one crate. `lib.rs`
  holds only `mod` and `pub use`; no `mod.rs`.
- Formatting: stable `rustfmt` with `max_width = 100`, otherwise its defaults. `clippy` reports
  no warning; `#[allow]` sits on the one item, with a `reason`.
- Names: `snake_case` crates, folders, files, functions (verb first), variables; `PascalCase`
  types, traits, variants; `K_UPPER_SNAKE` constants. A bool query reads as a question.
- Files: one primary type or trait per file, named for it; no `utils.rs`, `helpers.rs`,
  `common.rs`, `prelude.rs`; headers and doc comments below.
- Types: private by default, then `pub(crate)`; `pub` only for the crate's surface. Fields are
  private unless the type is plain data. A distinct meaning gets a newtype, never a bare
  `String` or `u64`. A closed set is an `enum` matched without `_`.
- Traits: a growing set of kinds is one trait with one type per kind; a trait holds no state and
  names what its caller needs. Dependencies arrive through `new`; no global mutable state.
  Generics by default, `dyn` when kinds mix at run time.
- Errors: each crate has its own error `enum`, one variant per cause, keeping the source error.
  A third-party error never crosses the public surface. No `unwrap`, `expect`, `panic!` or
  slicing that can panic outside tests. No `let _ =` on a `Result`.
- Safety: `unsafe_code = "forbid"` for the workspace; lifting it for a crate is the owner's.
- Async: only in crates that perform input or output. Never block in an `async fn`; never hold a
  lock guard across `.await`; every spawned task is joined or its handle kept.
- Logging (`logging`): the one crate the repository chose; values as fields, never formatted
  into the message.
- Tests: the built-in harness, one `test_<name>.rs` per source file, `source/<area>/<name>.rs`
  tested by `tests/<area>/test_<name>.rs` (`repository-layout`); no `#[cfg(test)]` module in `source/`; names read as behaviour.
- Comments (`source-comments`): the license block is five `//` lines; `//!` holds the file's
  sentence and author, at most six lines; `///` on every item, one summary sentence starting with
  its verb; `# Errors`, `# Panics`, `# Safety` only for a rule; no `/** */`. `lib.rs`, `main.rs`
  and a file that only declares modules have no test file.
- `cargo` runs only through the repository's CLI or scripts (`sushiskills`, default 2).
