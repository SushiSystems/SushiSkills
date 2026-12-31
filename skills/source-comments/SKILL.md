---
name: source-comments
description: Use when writing or reviewing a comment, a Doxygen block, a file header, a docstring or a license block in source code in a repository.
---

# Source Comments

A comment says what a thing does, in Doxygen form, and nothing else. A design's reason is written in
a design document; a comment may cite its path. Examples, the
license box and the Python header: [detail](references/detail.md); read it before
writing a file opening.

- File opening: license block, blank line, `@file` block of at most six lines with exactly
  `@file` (the file name), `@brief` (one sentence, starts with a verb), `@author` (a person), and
  optionally `@see` lines naming related files or pages. No `@date`, version or history.
- Nobody types the license box; the repository's tool writes it where it has one. A ported
  third-party file keeps the upstream copyright inside it (`dependencies`).
- Every public name carries a block that states its contract, at most eight lines. A private one
  carries a sentence only when its name does not say enough: a unit, a range, who owns it, what must
  hold. A block that repeats the name is deleted. `@brief` always, one sentence starting with its verb. `@param` only for a rule the caller keeps, `@tparam` only for
  a requirement, `@return` only when not obvious from `@brief`, `@pre` for a caller's
  precondition, `/**< */` on enumerators and aligned fields.
- A `//` comment in a body is one line, alone, stating an invariant the code relies on. What needs
  more, such as a lock order, a hardware fault worked around or the derivation of a test's expected
  value, goes in the block above the function that relies on it.
- Forbidden in source: why a design was chosen (to `docs/design/<TOPIC>/README.md`); history
  (the commit message); `TODO`, `FIXME`, `HACK`, `XXX` (finish it, or `backlog`, step 4); separator lines
  outside the license block (split the file); commented-out code (delete it); `@date`.
- Python: a module docstring of at most six lines after the license block, which is four `#`
  lines without a box; a shebang comes first; shell and CMake carry the same lines. Docstrings
  are Google-style: one summary sentence starting with its verb, `Args:`, `Returns:`, `Raises:`
  only when they state a rule. `#` follows the `//` rule.
- The check command enforces what it can of this (`project-tools`).
