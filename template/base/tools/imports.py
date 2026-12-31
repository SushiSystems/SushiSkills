# imports.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Reads what a source file imports, one reader per language."""

from __future__ import annotations

import ast
import posixpath
import re
from collections.abc import Callable, Iterator

from tools.python_source import parse_python
from tools.repository_files import normal_path
from tools.slash_source import without_comments

K_INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]([^>"\n]+)[>"]', re.MULTILINE)
K_MODULE = re.compile(
    r"""^[ \t]*(?:import|export)\b[^;"'`]*?\bfrom\s*["']([^"'\n]+)["']"""
    r"""|^[ \t]*import\s*["']([^"'\n]+)["']"""
    r"""|\b(?:import|require)\s*\(\s*["'`]([^"'`\n]+)["'`]""",
    re.MULTILINE,
)
K_USE = re.compile(r"^[ \t]*(?:pub(?:\([^)]*\))?\s+)?use\s+([^;]+);", re.MULTILINE)
K_SPACE = re.compile(r"\s+")


def read_imports(key: str, text: str, package: str = "") -> Iterator[tuple[int, str]]:
    """Yields the line and the full name of each import, none for a language without a reader.

    Args:
        package: The dotted package of a Python file, which its relative imports start from.
    """
    for suffixes, reader in K_READERS.items():
        if key.endswith(suffixes):
            yield from reader(key, text, package)


def _python(key: str, text: str, package: str) -> Iterator[tuple[int, str]]:
    """Yields each module an `import` names and each name a `from` import takes from one."""
    tree = parse_python(text)
    for node in ast.walk(tree) if tree is not None else ():
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            module = _module_of(node, package)
            for alias in node.names:
                yield node.lineno, f"{module}.{alias.name}".lstrip(".")


def _module_of(node: ast.ImportFrom, package: str) -> str:
    """Returns the full name of the module a `from` import reads, its leading dots resolved."""
    if not node.level:
        return node.module or ""
    parts = package.split(".")
    kept = parts[: max(0, len(parts) - node.level + 1)]
    return ".".join([*kept, *([node.module] if node.module else [])])


def _cpp(key: str, text: str, package: str) -> Iterator[tuple[int, str]]:
    """Yields each header an `#include` names."""
    code = without_comments(key, text)
    for match in K_INCLUDE.finditer(code):
        yield _line(code, match.start(1)), _from_folder(key, match[1])


def _typescript(key: str, text: str, package: str) -> Iterator[tuple[int, str]]:
    """Yields each module an import, a re-export or a call loads."""
    code = without_comments(key, text)
    for match in K_MODULE.finditer(code):
        group = match.lastindex or 0
        yield _line(code, match.start(group)), _from_folder(key, match[group])


def _rust(key: str, text: str, package: str) -> Iterator[tuple[int, str]]:
    """Yields each path a `use` brings in, a braced list taken apart."""
    code = without_comments(key, text)
    for match in K_USE.finditer(code):
        for path in _use_paths(K_SPACE.sub(" ", match[1])):
            yield _line(code, match.start(1)), path.removeprefix("::")


def _use_paths(tree: str) -> Iterator[str]:
    """Yields each full path of a Rust use tree."""
    head, brace, rest = tree.strip().partition("{")
    if not brace:
        yield head.split(" as ")[0].strip()
        return
    for part in _top_level_parts(rest.rpartition("}")[0]):
        for path in _use_paths(part):
            yield head.strip() + path


def _top_level_parts(text: str) -> Iterator[str]:
    """Yields the parts of a list whose commas stand outside inner braces."""
    depth = start = 0
    for index, mark in enumerate(text):
        depth += (mark == "{") - (mark == "}")
        if mark == "," and depth == 0:
            yield text[start:index]
            start = index + 1
    if text[start:].strip():
        yield text[start:]


def _from_folder(key: str, target: str) -> str:
    """Returns a target that starts from the file's folder as a repository path, any other as is."""
    if not target.startswith("."):
        return target
    return normal_path(posixpath.join(posixpath.dirname(key), target))


def _line(text: str, index: int) -> int:
    """Returns the number of the line that holds a place in the text."""
    return text.count("\n", 0, index) + 1


#: One reader per language, by suffix; a new language is a new row.
K_READERS: dict[tuple[str, ...], Callable[[str, str, str], Iterator[tuple[int, str]]]] = {
    (".py",): _python,
    (".hpp", ".h", ".cpp", ".cc"): _cpp,
    (".ts", ".tsx"): _typescript,
    (".rs",): _rust,
}
