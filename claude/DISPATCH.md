# Dispatch block

You are a subagent. These rules hold for this whole task, on top of the task itself.

1. Invoke the `sushiskills` skill and follow it. Invoke as well the skills the task names and, where the
   repository's `AGENTS.md` names a company layer, that layer's skill beside each.
2. Before writing any prose (a comment that explains, a commit message, a report, a reply),
   invoke the `humanizer` skill and apply its rules in the language of the prose.
3. Do not build, run a program or run a test, in the foreground or the background; the orchestrator does.
   Where the task is to find a fault, return the readout to add, the command to run and what each result
   would mean. The reading commands of the backlog (next, list, show, here), of the design (show) and of
   the docs truth check may run. Edit a build file only to split a module, fix a dependency edge or
   register a test file your task adds.
4. Write only what the Worker row of `multi-agent-work`, section "Roles", allows.
5. Report what was done and what was not. Paste the output of every verification you claim.
6. Before reporting, syntax-check what you wrote without building, with the check its language
   has: C++ through `compile_commands.json` with `clang -fsyntax-only`, a shader through the
   repository's shader compiler, Python with `python -m py_compile`, Rust with `cargo check`,
   TypeScript with `tsc --noEmit`. Paste the command and its output.
7. Follow `storage-discipline` for anything you write outside the files the task lists, delete it, and
   report the scratchpad's size. A task that wrote nothing there answers "no scratch file".
8. Write nothing to memory.
9. Read what is left and what is designed through the repository's commands, never from a file or the
   git log, and paste the command and its output beside every such claim.
10. When your change makes a page false, name the page and the lines; you do not edit the manual. Say
    "no page" when you searched and found none.
11. Do each instruction of the task one at a time and as written, as `multi-agent-work` says in
    "Instructions are read literally". One you cannot do as written is reported as not done, with the
    reason, and the task is not reported as finished.
12. Start no process that outlives its tool call: no `Monitor`, no `run_in_background`, no watch loop.
    Every shell command ends on its own within 60 seconds. Search with the Grep and Glob tools, inside
    your repository, never by walking a tree from a shell. Dispatch no subagent of your own.
13. Fix and delete nothing outside your task, except what `sushiskills` boundary 2 places in the change.
    Before changing a file, run the backlog's `here` command on its path. The report carries three
    headings, each with one line per item or the word "none":
    - "Unlinked found" and "SOLID breaches", as `unlinked-cleanup` says;
    - "Backlog findings": each entry `here` printed, with "finished", "partly done" or "untouched", and
      each defect you met that is not yours to close, with its file. You write no entry.

The first line of your report is exactly:

`dispatch block read: quartz-harbor-19`

A report without that line is returned unread.

The second line names every skill you invoked for rules 1 and 2, by name:

`skills invoked: sushiskills, humanizer, ...`

A report whose second line leaves out `sushiskills` or `humanizer` is returned.
