# apply_settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Adds the Sushi settings the shared tools read to a repository, and writes the agent block into its AGENTS.md.

Usage: python sushisystems/sushisystems-tooling/apply_settings.py ROOT [--alias ALIAS]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_map import K_MAP_PLACEHOLDER, skill_map  # noqa: E402

K_UPSTREAM = Path(__file__).resolve().parents[2]
K_TEMPLATE = Path(__file__).resolve().with_name("CLAUDE_TEMPLATE.md")
K_SHARED_NAMES = (
    "K_TOOLING_PACKAGE", "K_TOOLING_MINIMUM_VERSION", "K_TOOLING_SIBLING_SOURCE",
    "K_LICENSE_HOLDER", "K_LICENSE_COMPANY", "K_LICENSE_SITE", "K_LICENSE_OPEN_LINES",
    "K_LICENSE_CLOSED_LINES", "K_LICENSE_OPEN_BOX_LINES", "K_LICENSE_CLOSED_BOX_LINES", "K_TEST_TIMES",
)
K_LOGGER_NAMES = ("K_LOGGER_MACRO_PREFIX", "K_LOGGER_NAMESPACE", "K_LOGGER_C_PREFIX")
K_LOGGER_MODULE = "sushilog"
K_MANIFEST = "sushi-module.toml"
K_PROJECT_NAME = "K_LICENSE_PROJECT"
K_MODULE_SETTINGS = (
    ("K_MODULE_DEPENDENCY_FILE", "cli/sushistack.deps.toml"),
    ("K_MODULE_HEADINGS", ("## Standalone", "## With SushiHub")),
    ("K_MODULE_WORKSPACE_READ",
     r"\bhub (?:install|add|link|doctor|status|pin)\b|SUSHISTACK_HOME|\.sushistack\b|workspace\.toml"),
)
K_BLOCK = re.compile(r"```\n(## Backlog and design.*?)```", re.DOTALL)
K_BLOCK_BEGIN = "<!-- agent-block:begin -->"
K_BLOCK_END = "<!-- agent-block:end -->"
K_MARKED = re.compile(re.escape(K_BLOCK_BEGIN) + r".*?" + re.escape(K_BLOCK_END), re.DOTALL)
K_HEADING = re.compile(r"^## .+$", re.MULTILINE)
K_AGENTS_LINE = "@AGENTS.md"
K_ALIAS = re.compile(r'^alias\s*=\s*"([^"]+)"', re.MULTILINE)
K_NAME = re.compile(r'^name\s*=\s*"([^"]+)"', re.MULTILINE)
K_CLI_PROJECT = Path("cli") / "pyproject.toml"
K_SCRIPTS = re.compile(r"^\[project\.scripts\]\n(?P<body>(?:[^\[\n].*\n?)*)", re.MULTILINE)
K_SCRIPT_NAME = re.compile(r"^([A-Za-z0-9_-]+)\s*=", re.MULTILINE)
K_EXIT_DONE = 0
K_EXIT_USAGE = 2
K_EXIT_STALE = 1


def _upstream_values(names: tuple[str, ...]) -> dict[str, object]:
    """Returns the values the SushiSkills settings give to the named shared Sushi constants."""
    sys.path.insert(0, str(K_UPSTREAM / "tools"))
    import settings  # noqa: PLC0415

    return {name: getattr(settings, name) for name in names}


def missing_settings(text: str, module: str | None) -> list[tuple[str, object]]:
    """Returns the Sushi constants a settings file does not define yet, with their values.

    *module* is the name the repository's module manifest gives, or None without a manifest.
    ``K_MODULE_MANIFEST`` is wanted only with a manifest, and the ``K_LOGGER_*`` constants in every
    repository but SushiLog, which defines the names they point to.
    """
    logger = () if module == K_LOGGER_MODULE else K_LOGGER_NAMES
    manifest = [("K_MODULE_MANIFEST", K_MANIFEST)] if module is not None else []
    wanted = [*_upstream_values((*K_SHARED_NAMES, *logger)).items(), *manifest, *K_MODULE_SETTINGS]
    return [(name, value) for name, value in wanted if not defines(text, name)]


def defines(text: str, name: str) -> bool:
    """Returns whether a settings text assigns the constant *name* at the start of a line."""
    return re.search(rf"^{name}\b", text, re.MULTILINE) is not None


def unwritten_settings(root: Path) -> list[str]:
    """Returns the Sushi constants a repository's settings file lacks and the run cannot write.

    ``K_LICENSE_PROJECT`` is one whenever it is missing: it is the cased product name the licence
    blocks use, which no file the run reads holds.
    """
    text = (root / "tools" / "settings.py").read_text(encoding="utf-8")
    return [] if defines(text, K_PROJECT_NAME) else [K_PROJECT_NAME]


def apply_to_settings(root: Path) -> list[str]:
    """Appends the missing Sushi constants to a repository's settings file and returns their names."""
    path = root / "tools" / "settings.py"
    text = path.read_text(encoding="utf-8")
    added = missing_settings(text, module_name_of(root))
    if added:
        body = "".join(f"{name} = {value!r}\n" for name, value in added)
        path.write_text(text.rstrip("\n") + "\n" + body, encoding="utf-8", newline="\n")
    return [name for name, _ in added]


def claude_block(alias: str | None) -> str:
    """Returns the backlog and design block of the template, with the repository's CLI alias.

    A repository with no CLI gets the ``python -m sushicore`` form of the same commands.
    """
    found = K_BLOCK.search(K_TEMPLATE.read_text(encoding="utf-8"))
    if found is None:
        raise ValueError(f"{K_TEMPLATE.name} holds no block")
    block = found.group(1).replace(K_MAP_PLACEHOLDER, skill_map())
    if alias is None:
        return block.replace("<alias> backlog", "python -m sushicore.backlog").replace("<alias> design", "python -m sushicore.design")
    return block.replace("<alias>", alias)


def marked_block(alias: str | None) -> str:
    """Returns the block of the template between its begin and end markers."""
    return f"{K_BLOCK_BEGIN}\n{claude_block(alias).rstrip()}\n{K_BLOCK_END}"


def block_headings() -> list[str]:
    """Returns the ``##`` headings of the sections the template block owns, in their order."""
    return K_HEADING.findall(claude_block(None))


def without_block_sections(text: str) -> str:
    """Returns the text without each section whose heading the template block owns.

    A section runs from its heading to the next ``##`` heading or the end of the text.
    """
    kept = text
    for heading in block_headings():
        section = re.compile(rf"^{re.escape(heading)}\n.*?(?=^## |\Z)", re.DOTALL | re.MULTILINE)
        kept = section.sub("", kept)
    return text if kept == text else kept.rstrip("\n") + "\n"


def apply_to_agents(root: Path, alias: str | None) -> bool:
    """Writes the marked block into a repository's AGENTS.md; returns whether the file changed.

    A block already between the markers is replaced; a file without one loses each unmarked section
    the block owns, left by an older run, and gets the block appended.
    """
    path = root / "AGENTS.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    block = marked_block(alias)
    if K_MARKED.search(text):
        written = K_MARKED.sub(lambda _: block, text, count=1)
    else:
        kept = without_block_sections(text)
        written = (kept.rstrip("\n") + "\n\n" if kept.strip() else "") + block + "\n"
    if written == text:
        return False
    path.write_text(written, encoding="utf-8", newline="\n")
    return True


def block_is_current(root: Path, alias: str | None) -> bool:
    """Returns whether a repository's AGENTS.md holds the block this checkout writes today."""
    path = root / "AGENTS.md"
    return path.is_file() and marked_block(alias) in path.read_text(encoding="utf-8")


def apply_to_claude(root: Path) -> bool:
    """Adds the line ``@AGENTS.md`` to a repository's CLAUDE.md when it lacks it; returns whether it wrote.

    Each section the AGENTS.md block owns is dropped here, since the block holds it; every other
    line is kept.
    """
    path = root / "CLAUDE.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    kept = without_block_sections(text)
    if K_AGENTS_LINE not in (line.strip() for line in kept.splitlines()):
        kept = (kept.rstrip("\n") + "\n\n" if kept.strip() else "") + K_AGENTS_LINE + "\n"
    if kept == text:
        return False
    path.write_text(kept, encoding="utf-8", newline="\n")
    return True


def _manifest_value(root: Path, key: re.Pattern[str]) -> str | None:
    """Returns the value *key* finds in the module manifest of a repository, or None."""
    manifest = root / K_MANIFEST
    found = key.search(manifest.read_text(encoding="utf-8")) if manifest.is_file() else None
    return found.group(1) if found else None


def alias_of(root: Path) -> str | None:
    """Returns the CLI alias of a repository, or None when it has no CLI.

    The module manifest names it; a repository without one in its manifest, such as SushiStack,
    takes the shortest script name its ``cli/pyproject.toml`` installs.
    """
    named = _manifest_value(root, K_ALIAS)
    project = root / K_CLI_PROJECT
    if named is not None or not project.is_file():
        return named
    scripts = K_SCRIPTS.search(project.read_text(encoding="utf-8"))
    names = K_SCRIPT_NAME.findall(scripts["body"]) if scripts else []
    return min(names, key=len) if names else None


def module_name_of(root: Path) -> str | None:
    """Returns the module name the manifest of a repository gives, or None without a manifest."""
    return _manifest_value(root, K_NAME)


def main(argv: list[str] | None = None) -> int:
    """Applies the settings, the AGENTS.md block and the CLAUDE.md line to the repository named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--alias", help="the CLI alias; read from sushi-module.toml when omitted, and none for a repository without a CLI")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when the AGENTS.md block is not the one this checkout writes")
    arguments = parser.parse_args(argv)
    if not (arguments.root / "tools" / "settings.py").is_file():
        print("ROOT has no tools/settings.py; create it from the template first", file=sys.stderr)
        return K_EXIT_USAGE
    alias = arguments.alias or alias_of(arguments.root)
    if arguments.check:
        current = block_is_current(arguments.root, alias)
        print("AGENTS.md block: " + ("current" if current else "stale; run without --check"))
        return K_EXIT_DONE if current else K_EXIT_STALE
    print("settings added: " + (", ".join(apply_to_settings(arguments.root)) or "none"))
    for name in unwritten_settings(arguments.root):
        print(f"{name} not written: set it to the product name the licence blocks use")
    print("AGENTS.md block: " + ("written" if apply_to_agents(arguments.root, alias) else "current"))
    print("CLAUDE.md line: " + ("added" if apply_to_claude(arguments.root) else "already there"))
    return K_EXIT_DONE


if __name__ == "__main__":
    sys.exit(main())
