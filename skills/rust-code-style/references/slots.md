# Rust: the eight slots

What the doctrine leaves to the language. Read the slot your step touches; the rules of the code
itself are in `../SKILL.md`.

## Layout

**One module:**

```
Cargo.toml
src/
    lib.rs                mod and pub use, nothing else
    <area>.rs             declares the files of <area>/
    <area>/<name>.rs      the unit, and its unit tests at the end
tests/
    integration/
        main.rs           declares each test file as a module
        <behaviour>.rs
```

**More than one module:**

```
Cargo.toml                [workspace], shared versions and lints
modules/<tier>/<module>/
    README.md
    Cargo.toml
    src/lib.rs
    tests/integration/main.rs
```

Cargo finds both `src/lib.rs` and `tests/integration/main.rs` by itself, so a manifest names no path. One
folder with one `main.rs` builds one integration program per crate, where a file per test would link
one each.

Versions are written once, under `[workspace.dependencies]`; a crate says `workspace = true`. Lints
are written once too, and each crate takes them with `[lints] workspace = true`:

```toml
[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
indexing_slicing = "deny"
string_slice = "deny"
allow_attributes_without_reason = "deny"
```

Tests are the one exception, and it is written once in `clippy.toml` at the root, never as a crate-wide
`#![allow]`:

```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true
```

## Style

`rustfmt` and `clippy` decide, both run by the check command.

| Kind | Example |
| --- | --- |
| Crate, folder, file | `registry_service`, `scope_rule.rs` |
| Type, trait, variant | `AccessRequest`, `RolePolicy`, `ScopeRule::Assigned` |
| Function, method | `authorize`, `find_student` |
| Constant, static | `MAX_SESSION_MINUTES` |
| Bool query | `is_assigned`, `has_grant` |

Acronyms keep capitals: `HTTPServer`, `JSONReader`. A newtype keeps two arguments from being swapped:

```rust
pub struct StudentID(u64);
pub struct StaffID(u64);

fn is_assigned(&self, staff: StaffID, student: StudentID) -> bool;
```

An error keeps its source out of the surface:

```rust
#[derive(Debug)]
pub struct StoreError {
    kind: StoreErrorKind,
    source: Option<Box<dyn Error + Send + Sync>>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum StoreErrorKind {
    Unreachable,
    VersionConflict { expected: u64, found: u64 },
}
```

`StoreError` offers `kind()`. `Display` and `std::error::Error` are written by hand, or derived by a
crate the repository has approved (`dependencies`). Callers match on the kind; none parses a message.

## Comments

The licence block is four `//` lines, the same as Python's. `//!` holds the file's sentence and its
author, at most six lines. `///` on every public item, one summary sentence starting with its verb;
`# Errors`, `# Panics` and `# Safety` only where they state a rule. No `/** */`.

## Public surface

`pub` from the crate's root: what `lib.rs` re-exports. A deprecated name carries
`#[deprecated(since = "x.y.z", note = "use <replacement>")]`.

## Version source

`version` in the crate's `Cargo.toml`, or under `[workspace.package]` where the crates release together.
Code that prints it reads `env!("CARGO_PKG_VERSION")`.

## Paths and exports

A path is `&Path` or `PathBuf`. `to_string_lossy` is for a message only; a path stored or compared stays a
path. A library that C calls marks its functions `extern "C"` in one crate, whose `unsafe` the owner
approved.

## Testing

The built-in harness, run by `cargo nextest` where the repository has it. A promise of
`src/<area>/<name>.rs` is tested in the same file, in a `#[cfg(test)] mod tests` at its end. Such a test
calls what the module offers to the rest of the crate, never a private helper: it names each item it uses
and does not write `use super::*`. What a consumer of the crate sees, or what crosses modules, is tested
in `tests/integration/`.

The size opens the name and the rest is the promise: `small_authorize_refuses_an_unassigned_student`. The
project's `.config/nextest.toml` sets the timeout from that prefix. `lib.rs`, `main.rs` and a file that
only declares modules have no tests.

## Logging

The one crate the repository chose, usually `tracing`, with the values as fields, apart from the message:
`warn!(asset = %id, bytes, limit = MAX_BYTES, "asset rejected")`. The target is the module's path, which the
crate gives by itself. Only `main` installs a subscriber and reads the level from `<PREFIX>_LOG_LEVEL`.
