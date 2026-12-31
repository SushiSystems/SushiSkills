# The root README

Read this when writing or reshaping a repository's root `README.md`.

The root `README.md` is the first page a reader sees: each line answers a question a reader who
knows nothing of the project has, and everything else is a link into `docs/`. Its sections, in this order, none of them empty:

1. `# <Project>`, then one sentence: what it is and who it is for. Two CI or licence badges at
   most, on the line under the title.
2. The smallest real use: for a library, code under the example rule of `manual.md`, "Duplicated passages, examples, dashes"; for a tool, the commands a user types.
3. `## Build`: the commands that build and test it, one block; in a repository with a workspace tool,
   one part for each way to install it.
4. `## Benchmarks`, only where the repository records measured results in
   `docs/reference/BENCHMARKS.md`: one line naming the machine, the date, the build and the
   baseline, or saying which of them the page leaves unrecorded; a table of at most eight rows
   copied with their numbers from that page; a sentence naming where the project trails its
   baseline when every row shows a lead; and a link to the page.
5. `## Documentation`: a link to `docs/README.md`; `docs/CONTRIBUTING.md` for contributors.
6. `## Licence`: the licence by name, `LICENSE`, and `COMMERCIAL.md` and `NOTICE.md` where they
   exist.

A repository with no code to show, such as SushiSkills, replaces section 2 with a table of
where things are. Not on the page: a `## Status` section or any other account of what works and what
is left, which the backlog holds; a table of contents, emoji headings, a feature bullet list,
adjectives such as fast, powerful or seamless, and anything the manual already says.

`CONTRIBUTING.md` is `docs/CONTRIBUTING.md`; GitHub finds it there. `SECURITY.md` and
`CODE_OF_CONDUCT.md` are in `.github/`, as `repository-layout` says.
