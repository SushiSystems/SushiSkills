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

from tools.slash_source import comments_of

K_BLOCK_LINES = 8
K_SEPARATOR = re.compile(r"[-=*_~#]{5,}")
K_TAG = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
#: History wording a pattern can tell from a description of behaviour.
K_HISTORY = re.compile(
    r"\b(previously|formerly|fixed in (v?\d+\.\d+|#\d+|B-\d+|commit))\b", re.IGNORECASE
)
K_DATE_TAG = re.compile(r"[@\\]date\b")


@dataclass(frozen=True, slots=True)
class Comments:
    """Holds a file's comments below its licence block: each `(line number, text)`.

    `lines` are the comments with a line of their own; `trailing` stand after code on a line.
    """

    lines: tuple[tuple[int, str], ...]
    hash_marked: bool
    trailing: tuple[tuple[int, str], ...] = ()


def read_comments(key: str, lines: Sequence[str], start: int) -> Comments:
    """Returns the comments of a file from line index *start* on."""
    is_python = key.endswith(".py")
    found = _python_comments(lines) if is_python else _slash_comments(key, lines)
    below = [entry for entry in found if entry[0] > start]
    return Comments(
        tuple((number, text) for number, text, trailing in below if not trailing),
        is_python,
        tuple((number, text) for number, text, trailing in below if trailing),
    )


def rule_separator(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for each separator line."""
    for number, text in comments.lines:
        if K_SEPARATOR.search(text):
            yield number, "a separator line belongs nowhere: split the file"


def rule_history(comments: Comments) -> Iterator[tuple[int, str]]:
    """Yields a problem for each TODO tag, history word and date tag."""
    for number, text in sorted((*comments.lines, *comments.trailing)):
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


def _slash_comments(key: str, lines: Sequence[str]) -> Iterator[tuple[int, str, bool]]:
    """Yields the number, the text and whether code stands before it of each comment line."""
    for comment in comments_of(key, "\n".join(lines)):
        for offset, text in enumerate(comment.lines):
            yield comment.line + offset, text.strip(), comment.is_trailing


def _python_comments(lines: Sequence[str]) -> Iterator[tuple[int, str, bool]]:
    """Yields the number, the text and whether code stands before it of each Python comment."""
    source = io.StringIO("\n".join(lines) + "\n")
    try:
        tokens = list(tokenize.generate_tokens(source.readline))
    except (tokenize.TokenError, SyntaxError):
        return
    for token in tokens:
        row, column = token.start
        if token.type == tokenize.COMMENT:
            yield row, token.string, bool(lines[row - 1][:column].strip())
