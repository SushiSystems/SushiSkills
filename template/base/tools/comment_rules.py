# comment_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks the comments below a file's licence block (the `source-comments` skill)."""

from __future__ import annotations

import io
import re
import tokenize
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass

K_BLOCK_LINES = 8
K_SEPARATOR = re.compile(r"[-=*_~#]{5,}")
K_TAG = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
#: History wording a pattern can tell from a description of behaviour; `fixed in` only with a version.
K_HISTORY = re.compile(
    r"\b(previously|formerly|fixed in (v?\d+\.\d+|#\d+|B-\d+|commit))\b", re.IGNORECASE
)
K_DATE_TAG = re.compile(r"[@\\]date\b")


@dataclass(frozen=True, slots=True)
class Comments:
    """Holds a file's comments below its licence block: each `(line number, text)`."""

    lines: tuple[tuple[int, str], ...]
    hash_marked: bool


def read_comments(lines: Sequence[str], start: int, python: bool) -> Comments:
    """Returns the comment lines from index *start* on, in Python or a C-like language."""
    found = _python_comments(lines) if python else _slash_comments(lines)
    return Comments(tuple(entry for entry in found if entry[0] > start), python)


def rule_separator(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for each separator line."""
    for number, text in comments.lines:
        if K_SEPARATOR.search(text):
            yield number, "a separator line belongs nowhere: split the file"


def rule_history(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for each TODO tag, history word and date tag."""
    for number, text in comments.lines:
        match = K_TAG.search(text) or K_HISTORY.search(text) or K_DATE_TAG.search(text)
        if match:
            yield number, f"{match[0]!r} belongs in the backlog or in git"


def rule_comment_run(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for two or more line comments in a row."""
    for first, length in _runs(comments, _is_line_comment):
        if length > 1:
            yield first, f"{length} line comments in a row are a paragraph for a document"


def rule_block_length(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for a `///` symbol block over its limit."""
    for first, length in _runs(comments, lambda text, hashed: text.startswith("///")):
        if length > K_BLOCK_LINES:
            yield first, f"a symbol block is at most {K_BLOCK_LINES} lines"


K_RULES: tuple[Callable[[Comments], Iterator[tuple[int, str]]], ...] = (
    rule_separator,
    rule_history,
    rule_comment_run,
    rule_block_length,
)


def _is_line_comment(text: str, hash_marked: bool) -> bool:
    """Returns whether a comment line is a body comment, not a documentation comment."""
    if hash_marked:
        return text.startswith("#")
    return text.startswith("//") and not text.startswith(("///", "//!"))


def _runs(comments: Comments, wanted: Callable[[str, bool], bool]) -> Iterator[tuple[int, int]]:
    """Yields the first line and length of each run of adjacent lines that pass *wanted*."""
    first = previous = length = 0
    for number, text in comments.lines:
        if not wanted(text, comments.hash_marked):
            continue
        if length and number == previous + 1:
            length += 1
        else:
            if length:
                yield first, length
            first, length = number, 1
        previous = number
    if length:
        yield first, length


def _slash_comments(lines: Sequence[str]) -> Iterator[tuple[int, str]]:
    """Yields each line of a C-like file that opens or continues a comment."""
    inside = False
    for number, line in enumerate(lines, 1):
        text = line.strip()
        if inside or text.startswith(("//", "/*")):
            yield number, text
        if text.startswith("/*") or inside:
            inside = "*/" not in text


def _python_comments(lines: Sequence[str]) -> Iterator[tuple[int, str]]:
    """Yields each Python comment that has its line to itself."""
    source = io.StringIO("\n".join(lines) + "\n")
    try:
        tokens = list(tokenize.generate_tokens(source.readline))
    except (tokenize.TokenError, SyntaxError):
        return
    for token in tokens:
        row, column = token.start
        if token.type == tokenize.COMMENT and not lines[row - 1][:column].strip():
            yield row, token.string
