# check_logging.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that the project writes output through its logger, never around it."""

from __future__ import annotations

import ast
import re
from collections.abc import Iterator
from pathlib import Path

from tools.finding import format_finding
from tools.python_source import parse_python
from tools.repository_files import is_under, list_files
from tools.settings import read_table
from tools.slash_source import code_only
from tools.text_files import read_text

#: The Python calls that write around a logger.
K_PYTHON_OUTPUT = frozenset(
    {
        "print",
        "sys.stdout.write",
        "sys.stdout.writelines",
        "sys.stderr.write",
        "sys.stderr.writelines",
    }
)
#: The same of the languages read by pattern, over their code without comments and strings.
K_DIRECT_OUTPUT = {
    (".hpp", ".h", ".cpp", ".cc"): re.compile(
        r"\bstd::(?:cout|cerr|clog)\b|\bstd::(?:printf|fprintf|puts|print|println)\s*\("
        r"|(?<![\w:.>])(?:::)?(?:printf|fprintf|puts)\s*\("
    ),
    (".ts", ".tsx"): re.compile(r"\bconsole\.(?:log|info|warn|error|debug)\s*\("),
    (".rs",): re.compile(r"(?<![\w:])(?:std::)?(?:println|eprintln|print|eprint|dbg)!\s*[(\[{]"),
}
#: A build script speaks to its build tool through standard output.
K_BUILD_SCRIPT = "build.rs"
#: Folders where output is the point: the repository's tools, the skills and the tests.
K_ALLOWED = ("tools", "skills", "tests")


def rule_direct_output(key: str, text: str) -> Iterator[str]:
    """Yields a finding for each line that writes output without the logger."""
    numbers = _python_lines(text) if key.endswith(".py") else _pattern_lines(key, text)
    for number in sorted(set(numbers)):
        message = "writes output around the logger; log it, or allow the folder"
        yield format_finding(key, number, "rule_direct_output", message)


def check_logging(root: Path) -> list[str]:
    """Returns the findings over every source file outside the allowed folders."""
    allowed = K_ALLOWED + tuple(read_table(root, "logging").get("allow", []))
    suffixes = (".py", *(suffix for group in K_DIRECT_OUTPUT for suffix in group))
    return [
        finding
        for key in list_files(root, suffixes)
        if key.rsplit("/", 1)[-1] != K_BUILD_SCRIPT
        and not any(is_under(key, folder) for folder in allowed)
        for finding in rule_direct_output(key, read_text(root / key))
    ]


def _python_lines(text: str) -> Iterator[int]:
    """Yields the line of each Python call that writes output."""
    tree = parse_python(text)
    for node in ast.walk(tree) if tree is not None else ():
        if isinstance(node, ast.Call) and ast.unparse(node.func) in K_PYTHON_OUTPUT:
            yield node.lineno


def _pattern_lines(key: str, text: str) -> Iterator[int]:
    """Yields each line whose code matches the pattern of the file's language."""
    pattern = next((p for ends, p in K_DIRECT_OUTPUT.items() if key.endswith(ends)), None)
    if pattern is None:
        return
    for number, line in enumerate(code_only(key, text).splitlines(), 1):
        if pattern.search(line):
            yield number
