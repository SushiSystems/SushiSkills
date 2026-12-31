# What the documentation and design tools do

Read when a documentation or design checker reports a finding, or before using the design
tool's commands, the generated views, fact markers or the archive tools.

The repository's `design` commands write the document's fixed parts: the title, the status line, the metadata
lines, the six headings and the phase table. `design new <TOPIC> --modules <paths> --about
<text>` is the only way to open a topic; it refuses a module another topic owns, or one inside or
around it, and names that topic. `design page` and `design phase` add a page or a phase to a topic, and `design
phase-state` moves a phase and ships the topic when every phase is `verified` or `withdrawn`. The states are `planned`,
`building`, `built`, `verified` and `withdrawn`, and the phase ids are the integers 1, 2, 3. Two topics on one
subject are found with `design overlap` and joined with `design merge <INTO> <FROM>`, which makes
`FROM` a page of `INTO`, joins the phases and the modules, and rewrites every citation. The prose
inside the sections is the author's. The commands are in the design tool's own reference.

A repository that sets `K_DESIGN_TOPICS` in `tools/settings.py` also requires a term in
`docs/reference/GLOSSARY.md` for each topic name, and the topic map.

Three views are generated from this metadata and the phase tables, each between a begin and an end
marker (`<!-- topics:begin -->` and `<!-- topics:end -->`, and the same for `designs` and `work`):
the topic map in `docs/design/README.md`, a list of the topics that govern a module at the end of
its README, and the open work that names a topic's phases, at the end of its `Phases` section.
Nobody edits text between markers. `python -m sushicore.tools.documentation.generate_design_views` writes the views,
`--init` adds the markers, and `check_design_topics.py` fails a block that is out of date.

When a topic becomes a folder, or a folder a file, `python -m
sushicore.tools.documentation.repair_design_citations --apply` rewrites every citation of it in the manual and the source and reports the ones it cannot
place. A repair is never done by hand.

## A topic under revision

When an audit grades a topic insufficient and the owner keeps it to be revised, its folder moves
whole to `docs/design/_REVISION/<TOPIC>/` and its text is not changed; the audit's report says
what is wrong with it. The topic map lists it with the state `Revision`. Nothing new is written
into it and no work carries out its phases. It leaves in one of two ways: rewritten into
`docs/design/<TOPIC>/` in the format above, or deleted. After either move, and after the move in,
the same command relinks it, reading each link inside it from its former place.

## The archive

`docs/archive/` holds text that is no longer edited, and nothing new is moved into it. A
repository that still tracks one runs `python -m sushicore.tools.documentation.retire_archive --apply` once the
repository cites nothing in it: the tool tags the history `docs-archive-<date>`, unstages the
folder and ignores it, and the commit follows. A repository that sets `K_ARCHIVE_UNTRACKED` in
`tools/settings.py` has `check_design_topics.py` fail every line that cites the archive; each
such citation is repointed to the topic that holds the decision, or dropped. A decision that only
an archived folder held is not recovered.
`python -m sushicore.tools.documentation.drop_retired_citations --prefix docs/archive --apply` replaces each such
citation with a phrase naming the file, and does the same for the files of a deleted work folder.

The manual is never deleted; each commit that changes the code updates the pages it makes false.

## What the truth checker checks

`python -m sushicore.tools.documentation.check_docs_truth` checks what a tool can: every name and path a page
writes in code exists in the source, and every example comes from a file.

A name the source cannot hold, such as a third-party type or a target the build generates, goes in
`docs/.docs_truth_allow`: one regular expression per line, ` # reason` after it. An entry is a
finding when it is not a valid regular expression, when it has no reason, or when it matches
neither a name written in code in any page nor a path cited in code in any page.

## Following and facts

- `python -m sushicore.tools.documentation.check_docs_follow` checks the commits after `K_DOCS_FOLLOW_SINCE`
  in `tools/settings.py`, and the `commit-msg` hook refuses the commit before it exists.
- `python -m sushicore.tools.documentation.facts_cli apply` rewrites each quote from its fact;
  `cited-by ID`, `where ID` and `list` read the map. `check_docs_facts.py` checks the markers.
- `check_design_topics.py` fails a work folder whose `Implements` line names no phase, a
  stale generated view and a broken ownership rule; `check_design_format.py` the sections.
- `check_docs_layout.py` checks the tree, names, sizes and closed work past
  `K_CLOSED_GRACE_DAYS`, and refuses a new folder under `docs/agent/`.

## Files only these tools read

`docs/publish.toml` names what the repository publishes to its documentation host.
`docs/.docs_truth_allow` is described above. `docs/design/_REVISION/<TOPIC>/` is described under
"A topic under revision".
