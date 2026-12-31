# check_skill_snippets.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Checks that the Python, TOML and JSON examples of the skills parse; other languages need a compiler.

Usage: python tools/skills/check_skill_snippets.py [repository root] [--report] [--rule NAME]
"""

from __future__ import annotations

import ast
import json
import sys
import textwrap
import tomllib
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_page import Block, blocks_of  # noqa: E402
from sushicore.tools.checking.checker import Checker, Issue, run  # noqa: E402
from sushicore.tools.checking.ignored_paths import owned_files  # noqa: E402

K_FOLDERS = ("skills", "sushisystems", "claude")
#: One parser per language of the examples; each raises one of K_ERRORS on text that does not parse.
K_PARSERS: dict[str, Callable[[str], object]] = {
    "python": ast.parse,
    "toml": tomllib.loads,
    "json": json.loads,
}
K_ERRORS = (SyntaxError, tomllib.TOMLDecodeError, json.JSONDecodeError)


@dataclass(frozen=True, slots=True)
class Snippet:
    """Holds one example and the page it is on."""

    page: Path
    block: Block


def rule_parses(snippet: Snippet) -> Iterator[Issue]:
    """Yields an issue for an example its language refuses."""
    try:
        K_PARSERS[snippet.block.language](textwrap.dedent(snippet.block.code))
    except K_ERRORS as error:
        yield Issue(snippet.page, snippet.block.line, f"the {snippet.block.language} example does not parse: {error}")


def collect(paths: list[Path]) -> Iterable[Snippet]:
    """Returns each example, on the pages of a checkout's skills, of a language with a parser."""
    pages = [
        page
        for root in paths
        for page in owned_files(root)
        if page.suffix == ".md" and page.relative_to(root).parts[0] in K_FOLDERS
    ]
    return [
        Snippet(page, block)
        for page in pages
        for block in blocks_of(page.read_text(encoding="utf-8"))
        if block.language in K_PARSERS
    ]


K_CHECKER = Checker(
    description="Checks that the Python, TOML and JSON examples of the skills parse.",
    collect=collect,
    rules={"rule_parses": rule_parses},
)

if __name__ == "__main__":
    sys.exit(run(K_CHECKER))
