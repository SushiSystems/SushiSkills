---
name: file-formats
description: Use when defining, reading, writing or changing a persistent file format - JSON, TOML, YAML, a binary asset, a save file, a cache or a manifest - in a repository.
---

# File Formats

A persistent file stays on disk after the code that wrote it has changed: every persistent format the
project owns names its version, and every reader defines what it does with each version it meets. A file
whose format another tool owns, such as its settings, keeps that tool's rules. Example and excuses:
`references/detail.md`.

## Rules

1. **Keys are `snake_case`** in JSON, TOML and YAML.
2. **Every persistent file carries `format_version`**, an integer, at top level, in a binary
   header, or in the first line of a table or CSV.
3. **One module owns each format**: schema, reader, writer. Other modules go through it.
4. **Readers upgrade older versions.** A reader accepts every older version it has shipped and upgrades in memory,
   one version step at a time, each step its own function.
5. **Readers reject an unknown version.** A newer version is rejected with a status naming both versions,
   never read as the newest known.
6. **Writers write only the current version.**
7. **`format_version` rises when an older reader would misread the file.** That change is breaking for
   the release. A new optional field with a default is compatible: older readers ignore it.
8. **Input is not trusted.** Each count, offset and size is checked against the bytes left before
   anything is allocated, its product for overflow, nesting against a stated limit. Damage and a
   truncated file return a status; they never crash and are never replaced by a default.
9. **A save never destroys the old file.** Write a temporary file in the same folder, flush it to the
   disk, then replace the target in one call.

## Binary formats

- Open with a four-byte magic, then `format_version`. Every number is little-endian, the version
  included, and the format's page says so; there is no byte order marker.
- Every field has a fixed size and alignment, written in the owning module's `README.md`.
- Never write a struct's memory directly; serialise field by field.

## Documentation

The owning module's `README.md` holds the current schema and a table of every version the code
meets today: the release it first shipped in, what the reader does with it (reads, migrates, rejects)
and how it differs from the current one.
