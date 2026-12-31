# slash_source.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Splits the text of a C-like file (C++, TypeScript, Rust) into its code and its comments."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

K_COMMENT = r"(?P<comment>//[^\n]*|/\*.*?(?:\*/|\Z))"
K_CHARACTER = r"'(?:\\[^\n]{1,9}?|[^'\\\n])'"
#: What else hides text in each language, by suffix: its strings, its characters, its raw strings.
K_LITERALS = {
    (".rs",): (r'\bb?r(?P<hashes>#*)".*?"(?P=hashes)', r'"(?:\\.|[^"\\])*"', K_CHARACTER),
    (".ts", ".tsx"): (
        r'"(?:\\.|[^"\\\n])*"',
        r"'(?:\\.|[^'\\\n])*'",
        r"`(?:\\.|[^`\\])*`",
    ),
    (".hpp", ".h", ".cpp", ".cc", ".glsl"): (
        r'R"(?P<mark>[^\s()\\]{0,16})\(.*?\)(?P=mark)"',
        r'"(?:\\.|[^"\\\n])*"',
        K_CHARACTER,
    ),
}
K_TOKENS = {
    suffixes: re.compile("|".join((K_COMMENT, *literals)), re.DOTALL)
    for suffixes, literals in K_LITERALS.items()
}
K_NOT_BREAK = re.compile(r"[^\n]")


@dataclass(frozen=True, slots=True)
class Comment:
    """Holds one comment: its first line, its lines as written and whether code stands before it."""

    line: int
    lines: tuple[str, ...]
    is_trailing: bool


def comments_of(key: str, text: str) -> Iterator[Comment]:
    """Yields each comment of a file, in order."""
    for match in _token(key).finditer(text):
        if match["comment"] is None:
            continue
        start = text.rfind("\n", 0, match.start()) + 1
        yield Comment(
            text.count("\n", 0, match.start()) + 1,
            tuple(match["comment"].split("\n")),
            bool(text[start : match.start()].strip()),
        )


def without_comments(key: str, text: str) -> str:
    """Returns the text with each comment blanked, every line where it was."""
    return _token(key).sub(
        lambda match: _blank(match[0]) if match["comment"] else match[0], text
    )


def code_only(key: str, text: str) -> str:
    """Returns the text with each comment and each literal blanked, every line where it was."""
    return _token(key).sub(lambda match: _blank(match[0]), text)


def _token(key: str) -> re.Pattern[str]:
    """Returns the pattern of the comments and literals of a file's language."""
    return next(token for suffixes, token in K_TOKENS.items() if key.endswith(suffixes))


def _blank(text: str) -> str:
    """Returns spaces in place of a text, its line breaks kept."""
    return K_NOT_BREAK.sub(" ", text)
