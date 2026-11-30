# Rust code style: layouts and examples

Elaboration of the rules in `../SKILL.md`: the crate layouts, the manifest lines and examples of
naming, errors and tests.

## Layout

**One module:**

```
Cargo.toml                [lib] path = "source/lib.rs"
source/
    lib.rs                mod and pub use, nothing else
    <area>.rs             declares the files of <area>/
    <area>/<name>.rs
tests/
    main.rs               declares each test file as a module
    <area>/test_<name>.rs
```

**More than one module:**

```
Cargo.toml                [workspace], shared versions and lints
modules/<tier>/<module>/
    README.md
    Cargo.toml
    source/lib.rs
tests/<tier>/<module>/
    main.rs
    test_<name>.rs
```

## Manifests

Each crate builds one test program, so its `Cargo.toml` names the entry and turns discovery off:

```toml
[package]
autotests = false

[lib]
path = "source/lib.rs"

[[test]]
name = "access"
path = "../../../tests/domain/access/main.rs"
```

Versions are written once, under `[workspace.dependencies]`; a crate says `workspace = true`.
Lints are written once, and each crate takes them with `[lints] workspace = true`:

```toml
[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
indexing_slicing = "deny"
```

A test program lifts the panic lints with `#![allow(...)]` in its `main.rs`.

## Naming examples

| Kind | Example |
| --- | --- |
| Crate, folder, file | `registry_service`, `scope_rule.rs` |
| Type, trait, variant | `AccessRequest`, `RolePolicy`, `ScopeRule::Assigned` |
| Function, method | `authorize`, `find_student` |
| Constant | `K_MAX_SESSION_MINUTES` |
| Bool query | `is_assigned`, `has_grant` |

Acronyms are words: `HttpServer`, `JsonReader`.

## Newtypes

```rust
pub struct StudentId(u64);
pub struct StaffId(u64);

fn is_assigned(&self, staff: StaffId, student: StudentId) -> bool;   // arguments cannot swap
```

## Errors

```rust
#[derive(Debug)]
pub enum StoreError {
    Unreachable { source: std::io::Error },
    VersionConflict { expected: Version, found: Version },
}
```

`Display` and `std::error::Error` are written by hand, or derived by a crate the repository has
approved (`dependencies`). Callers match on variants; none parses a message.

## Closed sets

```rust
match decision {
    Decision::Allow => serve(),
    Decision::Refuse => refuse(),
}   // a new variant fails to compile here, so no call site is missed
```

## Tests

`tests/domain/access/main.rs`:

```rust
mod test_authorize;
```

Example name: `authorize_refuses_an_unassigned_student`. A test reaches the crate through its
public surface only.
