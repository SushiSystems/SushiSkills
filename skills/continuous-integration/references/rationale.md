# Continuous integration: rationale

Read this to learn why a rule of `../SKILL.md` exists. A reason grants no exception: a case the rules
do not cover is the owner's.

## MemorySanitizer

MemorySanitizer is not run because it needs every library in the process instrumented.

## Pushes that need no run

A push that changes only prose cannot change what the build, the tests or the sanitizers see.
A run for it occupies the runners for an hour while it waits for the run queued before it.
GitHub looks for a skip marker in every commit message of a push, so a marker on one commit also
skips the code pushed beside it; a path filter reads the files of the whole push.

## A failing run

The rest of a failing run is not waited for because its remaining jobs cannot change the fix made
from the first failed job.
