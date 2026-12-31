---
name: api-stability
description: Use when changing, renaming or removing a public function, type, header, CLI command or file format, when deprecating something, or when a lower-tier repository releases and repositories above it must follow.
---

# API Stability

Every caller, here and in the repositories above, relies on the public surface staying as
documented. It changes only on purpose, with a changelog entry, and in tier order. Read
`references/excuses.md` when you think a change is harmless.

## What is public

Every installed header outside a `Detail` namespace (C++), re-exported from `__init__.py` (Python) or
`index.ts` (TypeScript), or `pub` from a crate's root (Rust); CLI commands and flags; file formats
(`file-formats`). Everything else is private and may change in any commit.

## Deprecation

1. Mark it: `[[deprecated("use <replacement>")]]`, `warnings.warn(..., DeprecationWarning, stacklevel=2)`,
   which names the caller's line, `#[deprecated(note = "use <replacement>")]`, or
   `/** @deprecated use <replacement> */`.
2. Add a changelog entry naming the replacement.
3. Keep it through at least the next MINOR release.
4. Remove it later as a breaking change, `!` in the commit subject.

Before `v1.0.0` step 3 may be skipped, but the removal is still a breaking entry with `!`. A
deprecated surface forwards to its replacement; it never keeps a second implementation.

## Export boundary

Exported symbols carry `<PREFIX>_API`; default visibility is hidden. A caller compiled earlier breaks
when an exported type changes its layout or its base classes, a virtual function is added, removed or
moved, an enumerator gets another value, an exported function changes its signature, or an inline body
starts to disagree with the library's. Each is a breaking change.

## Across repositories

Repositories depend on each other in tiers, lowest first.

1. Pin every dependency on another of the organisation's repositories to an exact tag, `v0.3.2`,
   never a branch or range.
2. When a lower repository releases, those above upgrade in tier order, each in its own upgrade
   commit (`commits`), followed by its own release if its changelog calls for one. Until the last one
   has moved, the workspace holds two versions; that is allowed while the named upgrade is open, and
   no program links both.
3. A break that callers in other repositories must follow ships in two releases: the first adds the
   new surface and keeps the old one, the callers move, the next removes the old one.
4. No repository depends on unreleased work of another; the lower one releases first.
5. A dependency has one version across the workspace. Two pins at different versions with no upgrade
   open are a defect; the workspace tool reports the split, and rule 2's upgrade runs through its
   graph-walking command, never by hand edits repository by repository.
