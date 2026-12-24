# check_logging.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that the project writes output through its logger, never around it."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from pathlib import Path

from tools.finding import format_finding
from tools.repository_files import is_under, list_files
from tools.settings import read_table

#: The calls that write around a logger, by language.
K_DIRECT_OUTPUT = {
    (".py",): re.compile(r"^\s*print\("),
    (".hpp", ".h", ".cpp", ".cc"): re.compile(
        r"std::(cout|cerr|clog)\b|(?<![\w:])(printf|fprintf|puts)\("
    ),
    (".ts", ".tsx"): re.compile(r"\bconsole\.(log|info|warn|error|debug)\("),
    (".rs",): re.compile(r"(?<![\w:])(println|eprintln|print|eprint|dbg)!\s*[(\[{]"),
}
#: A build script speaks to its build tool through standard output.
K_BUILD_SCRIPT = "build.rs"
K_COMMENT = re.compile(r"^\s*(#|//|\*|/\*)")
#: Folders where output is the point: the repository's tools, the skills and the tests.
K_ALLOWED = ("tools", "skills", "tests")


def rule_direct_output(key: str, lines: Sequence[str]) -> Iterator[str]:
    """Yields a finding for each line that writes output without the logger."""
    pattern = next(
        (regex for suffixes, regex in K_DIRECT_OUTPUT.items() if key.endswith(suffixes)), None
    )
    if pattern is None:
        return
    for number, line in enumerate(lines, 1):
        if not K_COMMENT.match(line) and pattern.search(line):
            message = "writes output around the logger; log it, or allow the folder"
            yield format_finding(key, number, "rule_direct_output", message)


def check_logging(root: Path) -> list[str]:
    """Returns the findings over every source file outside the allowed folders."""
    allowed = K_ALLOWED + tuple(read_table(root, "logging").get("allow", []))
    suffixes = tuple(suffix for group in K_DIRECT_OUTPUT for suffix in group)
    return [
        finding
        for key in list_files(root, suffixes)
        if key.rsplit("/", 1)[-1] != K_BUILD_SCRIPT
        and not any(is_under(key, folder) for folder in allowed)
        for finding in rule_direct_output(
            key, (root / key).read_text(encoding="utf-8").splitlines()
        )
    ]
