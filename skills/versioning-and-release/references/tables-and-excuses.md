# Versioning and release: version source, commands and excuses

Read this to find the file that holds the version, to cut or report a release, or when an excuse
from the list below comes to mind. The rules themselves are in `../SKILL.md`.

## Where the version is stored

The language's own package file holds it: the `Version source` slot of the language's pack names the file
and how code reads it. Anything else that shows the version is generated from that file or reads it.

A repository with no package file, such as one of documents, has it in the latest `## vX.Y.Z` heading of
`docs/reference/CHANGELOG.md`.

## Cutting a release: commands

The tag is annotated:

```
git tag -a vX.Y.Z -m "vX.Y.Z"
```

## Report form

`Next release: v0.3.3 (patch), 4 entries since v0.3.2.`

## Excuses

- "It is only a small feature, so a patch bump is fine." → the bump rules decide, not the size.
- "I will retag the release to include this fix." → a new PATCH.
- "The version in the package file and the tag can differ for now." → one source of truth.
- "The owner will notice it is time to release." → tracking is the agent's job.
- "The checkers pass, so the manual is ready." → a checker reads names and paths; a reviewer
  reads the sentences.

## Why the manual is read before a release

The docs truth check catches a stale name or path; only a reader catches a sentence that
describes behaviour the code has lost.
