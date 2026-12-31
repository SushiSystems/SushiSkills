---
name: platform-portability
description: Use when writing code that differs between Windows and Linux, adding a preprocessor platform check, exporting symbols from a shared library, handling file paths, or touching DLL and shared-object loading, in a repository.
---

# Platform Portability

Windows and Linux are both supported equally. Platform differences are behind one interface in one
location; everything else is written once. Read `references/export-macro.md` for the export macro
and the excuses.

## Where platform code goes

1. `#ifdef _WIN32`, `#ifdef __linux__` and the checks for any other platform appear only in
   the platform module or in adapter files `<name>_windows.cpp`, `<name>_linux.cpp`. The one header
   that defines the export macro is the exception.
2. Every other module calls the platform module's interface and has no platform checks.
3. A new platform adds adapter files, never branches in shared code.

## Shared libraries

- Every exported symbol carries `<PREFIX>_API`, defined once per library.
- Default symbol visibility is hidden everywhere; only `<PREFIX>_API` symbols export.
- During development the project CLI sets the DLL and shared-object search path, never a hand copy
  or a run from the build system. The build stages runtime libraries as `build-throughput` says.

## Paths and text

- A path has the language's own path type, named in the `Paths and exports` slot of its pack, from the
  argument to the file call; no hand-written separators or string concatenation.
- A path becomes text once, as UTF-8, where people or a file need it. A conversion to the machine's code
  page loses characters on Windows.
- Paths shown to people or written to files use forward slashes.
- Text files are UTF-8, LF, pinned by `.gitattributes`; only `.bat`, `.cmd` and `.ps1` are CRLF.
- File names are compared case-sensitively, even on Windows.

## Types and behaviour

- Fixed-width integers (`std::uint32_t`) wherever size matters; never `long`.
- Sort directory listings; never rely on their order.
- State locale and encoding; never rely on the platform default.
