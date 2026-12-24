# check_source_comments.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks each source file's comments: its licence block, its file block and those below."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.comment_rules import K_RULES as K_COMMENT_RULES
from tools.comment_rules import read_comments
from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.settings import read_table

K_PYTHON = (".py",)
K_CPP = (".hpp", ".h", ".cpp", ".cc", ".glsl", ".ts", ".tsx")
K_RUST = (".rs",)
#: Folders whose files carry the licence of the project they come from.
K_UPSTREAM = ("tools", "skills")
K_FILE_BLOCK_LINES = 6
K_BOX_EDGE = re.compile(r"^/\*{20,}/$")
K_BRIEF = re.compile(r"^ \* @brief [A-Z][a-z]+s\b")
K_MODULE_DOC = re.compile(r"^//! [A-Z][a-z]+s\b")
K_SUMMARY = re.compile(r'^"""[A-Z][a-z]+s\b')


@dataclass(frozen=True, slots=True)
class Source:
    """Holds one source file, its name and the licence lines the project sets."""

    key: str
    lines: tuple[str, ...]
    licence: tuple[str, ...]

    @property
    def name(self) -> str:
        """Returns the file name."""
        return self.key.rsplit("/", 1)[-1]


def rule_python_header(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem for a Python file whose `#` block lacks its name or a licence line."""
    lines = source.lines[_shebang(source.lines) :]
    if not lines or lines[0] != f"# {source.name}":
        yield 1, f"the first line is # {source.name}"
        return
    yield from _licence_problems(source, [line[2:] for line in _leading(lines, "#")])


def rule_python_docstring(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem unless a docstring of at most six lines, starting with a verb, follows."""
    offset = _shebang(source.lines)
    start = offset + len(_leading(source.lines[offset:], "#"))
    rest = source.lines[start:]
    first = next((n for n, line in enumerate(rest) if line.strip()), None)
    if first is None or not K_SUMMARY.match(rest[first]):
        yield start + 1, "a module docstring starting with a verb follows the licence block"
        return
    if rest[first].count('"""') >= 2:
        return
    close = next((n for n in range(first + 1, len(rest)) if '"""' in rest[n]), len(rest))
    if close - first + 1 > K_FILE_BLOCK_LINES:
        yield start + first + 1, f"the module docstring is at most {K_FILE_BLOCK_LINES} lines"


def rule_cpp_licence(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem for a C or C++ file without its licence box, its name or a licence line."""
    if not source.lines or not K_BOX_EDGE.match(source.lines[0]):
        yield 1, "the file opens with the licence box"
        return
    box = list(_box(source.lines))
    if not box or box[0] != source.name:
        yield 2, f"the box names the file {source.name}"
    for wanted in source.licence:
        if wanted not in box:
            yield 1, f"the licence box lacks the line: {wanted}"


def rule_cpp_file_block(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem unless a `@file` block of at most six lines follows the box."""
    start = next((n for n, line in enumerate(source.lines) if line.rstrip() == "/**"), None)
    if start is None:
        yield 1, "a /** @file block follows the licence box"
        return
    end = next((n for n in range(start, len(source.lines)) if "*/" in source.lines[n]), start)
    block = source.lines[start : end + 1]
    if f" * @file {source.name}" not in block:
        yield start + 1, f"the file block names @file {source.name}"
    if not any(K_BRIEF.match(line) for line in block):
        yield start + 1, "the file block has an @brief starting with a verb"
    if not any(line.startswith(" * @author ") for line in block):
        yield start + 1, "the file block names an @author"
    if len(block) > K_FILE_BLOCK_LINES:
        yield start + 1, f"the file block is at most {K_FILE_BLOCK_LINES} lines"


def rule_rust_licence(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem for a Rust file whose `//` block lacks its name or a licence line."""
    block = _rust_licence(source.lines)
    if not block or block[0] != f"// {source.name}":
        yield 1, f"the first line is // {source.name}"
        return
    yield from _licence_problems(source, [line[3:] for line in block])


def rule_rust_file_block(source: Source) -> Iterator[tuple[int, str]]:
    """Yields a problem unless a `//!` block of at most six lines follows the licence block."""
    start = len(_rust_licence(source.lines))
    while start < len(source.lines) and not source.lines[start].strip():
        start += 1
    block = _leading(source.lines[start:], "//!")
    if not block or not K_MODULE_DOC.match(block[0]):
        yield start + 1, "a //! block starting with a verb follows the licence block"
    elif len(block) > K_FILE_BLOCK_LINES:
        yield start + 1, f"the //! block is at most {K_FILE_BLOCK_LINES} lines"


def rule_comments(source: Source) -> Iterator[tuple[int, str]]:
    """Yields each problem of the comments below the licence block."""
    python = source.key.endswith(K_PYTHON)
    comments = read_comments(source.lines, _licence_end(source), python)
    for rule in K_COMMENT_RULES:
        yield from rule(comments)


K_RULES: dict[tuple[str, ...], tuple[Callable[[Source], Iterator[tuple[int, str]]], ...]] = {
    K_PYTHON: (rule_python_header, rule_python_docstring, rule_comments),
    K_CPP: (rule_cpp_licence, rule_cpp_file_block, rule_comments),
    K_RUST: (rule_rust_licence, rule_rust_file_block, rule_comments),
}


def check_source(source: Source) -> list[str]:
    """Returns the findings of the rules of a file's language."""
    return [
        format_finding(source.key, line, rule.__name__, message)
        for suffixes, rules in K_RULES.items()
        if source.key.endswith(suffixes)
        for rule in rules
        for line, message in rule(source)
    ]


def check_source_comments(root: Path) -> list[str]:
    """Returns the findings over every source file the project owns."""
    licence = tuple(read_table(root, "source_comments").get("licence", []))
    keys = [
        key
        for key in list_files(root, K_PYTHON + K_CPP + K_RUST)
        if not any(is_under(key, folder) for folder in K_UPSTREAM)
    ]
    return [
        finding
        for key in keys
        for finding in check_source(
            Source(key, tuple((root / key).read_text(encoding="utf-8").splitlines()), licence)
        )
    ]


def _licence_problems(source: Source, block: list[str]) -> Iterator[tuple[int, str]]:
    """Yields a problem for each licence line a `#` or `//` block lacks."""
    for wanted in source.licence:
        if wanted not in block:
            yield 1, f"the licence block lacks the line: {wanted}"


def _rust_licence(lines: Sequence[str]) -> list[str]:
    """Returns the plain `//` lines a Rust file opens with."""
    found = []
    for line in lines:
        if not line.startswith("//") or line.startswith(("//!", "///")):
            break
        found.append(line)
    return found


def _licence_end(source: Source) -> int:
    """Returns how many lines the licence block of a file takes."""
    if source.key.endswith(K_PYTHON):
        offset = _shebang(source.lines)
        return offset + len(_leading(source.lines[offset:], "#"))
    if source.key.endswith(K_RUST):
        return len(_rust_licence(source.lines))
    box = 0
    for line in source.lines:
        if not (line.startswith("/*") and line.rstrip().endswith("*/")):
            break
        box += 1
    return box


def _shebang(lines: Sequence[str]) -> int:
    """Returns 1 when the file opens with a shebang line, else 0."""
    return 1 if lines and lines[0].startswith("#!") else 0


def _leading(lines: Sequence[str], mark: str) -> list[str]:
    """Returns the lines at the top that start with a mark."""
    found = []
    for line in lines:
        if not line.startswith(mark):
            break
        found.append(line)
    return found


def _box(lines: Sequence[str]) -> Iterator[str]:
    """Yields the text of each box line, until the box closes after its third edge."""
    edges = 0
    for line in lines:
        if K_BOX_EDGE.match(line):
            edges += 1
            if edges == 4:
                return
            continue
        if not line.startswith("/*"):
            return
        yield line[2:].removesuffix("*/").strip()
