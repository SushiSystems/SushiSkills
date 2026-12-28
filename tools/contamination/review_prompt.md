# The order a reviewing session gets

`review.py` puts the files that hold the task and the change in place of `<task>` and `<change>`.

<!-- order:begin -->
Another agent did the task in <task>. <change> shows what it changed, and the changed files are here at their
paths. Check the change against the skills, never against what the project usually does.

1. Load `sushiskills`. For each file of the change, load every skill its map names for that kind of file.
2. Go through those skills rule by rule and compare each rule with the lines the change added, with the names and
   places of its files, and with what the README says the module is.
3. Correct every breach the change added. Keep the behaviour the task asks for. Leave older code as it is, except
   where a correction needs it to move. A ruling the owner wrote in the repository stands.
4. To remove or move a file when you cannot delete, write its new place and leave the old file empty.
5. Search for every use of a name before you change it.

In the reply, name each breach with its rule and what you did.
<!-- order:end -->
