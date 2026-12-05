# init_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Initialises a repository from the template and the generic skills.

Usage: python tools/repository/init_repository.py <target> [--name NAME] [--lang NAME]...
    [--ci] [--update]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manifest import (  # noqa: E402
    K_MANIFEST,
    Manifest,
    digest,
    read_manifest,
    write_manifest,
)

K_SOURCE = Path(__file__).resolve().parents[2]
#: The skills every repository receives; a language adds its code-style skill.
K_CORE_SKILLS: tuple[str, ...] = (
    "sushiskills",
    "humanizer",
    "documentation",
    "design",
    "backlog",
    "commits",
    "git-workflow",
    "testing",
    "debugging",
    "dependencies",
    "logging",
    "file-formats",
    "repository-layout",
    "source-comments",
    "api-stability",
    "storage-discipline",
    "unlinked-cleanup",
    "project-tools",
)
K_SKILL_MAP = "skills/sushiskills/references/skill-map.md"
K_MAP_ROW = re.compile(r"^\|.*\| `([a-z0-9-]+)` \|$")
K_MAP_NOTE = "> Changed from SushiSkills: init removed the rows of skills not copied here.\n"
K_URL = "https://github.com/SushiSystems/SushiSkills"
#: Files under skills/ or tools/ that become the project's own.
K_PROJECT_OWNED = frozenset({"tools/steps.toml", "tools/README.md"})
K_SOURCE_LICENCE_LINE = b"# Licensed under the Apache License 2.0. See LICENSE."
K_COPIED_LICENCE_LINE = (
    b"# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init."
)


class InitError(Exception):
    """Reports a request that init refuses."""


@dataclass(frozen=True, slots=True)
class Request:
    """Holds what to initialise and how."""

    target: Path
    name: str
    languages: tuple[str, ...]
    with_ci: bool
    is_update: bool


def languages_available() -> tuple[str, ...]:
    """Returns the languages the template knows."""
    folder = K_SOURCE / "template" / "languages"
    return tuple(sorted(path.name for path in folder.iterdir() if path.is_dir()))


def plan(request: Request) -> dict[str, bytes]:
    """Returns every file of the new repository, keyed by its path inside it.

    Raises:
        InitError: a language is unknown or a skill folder is missing.
    """
    unknown = set(request.languages) - set(languages_available())
    if unknown:
        raise InitError(f"unknown language: {', '.join(sorted(unknown))}")
    files = _base_files(request)
    files.update(_skill_files(request.languages))
    files.update(_language_files(request.languages))
    if request.with_ci:
        files.update(_ci_files(request.languages))
    files["NOTICE.md"] = _notice()
    return files


def is_upstream_owned(key: str) -> bool:
    """Returns whether --update replaces the file."""
    if key in K_PROJECT_OWNED:
        return False
    return key.startswith(("skills/", "tools/"))


def initialise(request: Request) -> list[str]:
    """Writes the planned files and the manifest and returns the paths written.

    Raises:
        InitError: a file exists already, an update target has no manifest, or an update
            would replace or delete a file the project edited.
    """
    if request.is_update:
        return _update(request)
    files = plan(request)
    taken = sorted(key for key in files if (request.target / key).exists())
    if taken:
        raise InitError(f"will not overwrite: {', '.join(taken)}")
    _write(request.target, files)
    _record(request.target, request.languages, files)
    return sorted(files)


def _update(request: Request) -> list[str]:
    """Replaces the upstream-owned files and deletes those no longer copied."""
    manifest = read_manifest(request.target)
    if manifest is None:
        raise InitError(f"--update needs {K_MANIFEST}, which init writes")
    languages = tuple(dict.fromkeys((*manifest.languages, *request.languages)))
    planned = plan(replace(request, languages=languages))
    files = {key: data for key, data in planned.items() if is_upstream_owned(key)}
    edited = sorted(
        key
        for key in {*manifest.files, *files}
        if _is_edited(request.target / key, manifest.files.get(key), files.get(key))
    )
    if edited:
        raise InitError(f"edited since init, move or restore: {', '.join(edited)}")
    for key in set(manifest.files) - set(files):
        (request.target / key).unlink(missing_ok=True)
    _write(request.target, files)
    _record(request.target, languages, files)
    return sorted(files)


def _is_edited(path: Path, recorded: str | None, planned: bytes | None) -> bool:
    """Returns whether a file holds something neither init wrote nor would write."""
    if not path.is_file():
        return False
    current = digest(path.read_bytes())
    return current != recorded and (planned is None or current != digest(planned))


def _write(target: Path, files: Mapping[str, bytes]) -> None:
    """Writes each file under the target."""
    for key, data in files.items():
        path = target / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if key.startswith("tools/hooks/"):
            path.chmod(0o755)


def _record(target: Path, languages: tuple[str, ...], files: Mapping[str, bytes]) -> None:
    """Writes the manifest of the upstream-owned files."""
    owned = {key: digest(data) for key, data in files.items() if is_upstream_owned(key)}
    write_manifest(target, Manifest(_source_commit(), languages, owned))


def _source_commit() -> str:
    """Returns the commit of the checkout init runs from."""
    done = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=K_SOURCE,
        capture_output=True,
        text=True,
        check=False,
    )
    return done.stdout.strip() or "unknown"


def _base_files(request: Request) -> dict[str, bytes]:
    """Returns the base template with the project name filled in."""
    name = request.name.encode("utf-8")
    files = {}
    for key, data in _tree(K_SOURCE / "template" / "base", "").items():
        if key.endswith(".md"):
            data = data.replace(b"{{name}}", name)
        files[key] = data.replace(K_SOURCE_LICENCE_LINE, K_COPIED_LICENCE_LINE)
    return files


def _skill_files(languages: Sequence[str]) -> dict[str, bytes]:
    """Returns the copied skills, their licence and the filtered skill map."""
    names = [*K_CORE_SKILLS, *(f"{language}-code-style" for language in languages)]
    names += [name for language in languages for name in _language_skills(language)]
    names = list(dict.fromkeys(names))
    files: dict[str, bytes] = {}
    for name in names:
        folder = K_SOURCE / "skills" / name
        if not (folder / "SKILL.md").is_file():
            raise InitError(f"no skill {name}")
        files.update(_tree(folder, f"skills/{name}/"))
    files["skills/LICENSE"] = (K_SOURCE / "LICENSE").read_bytes()
    files[K_SKILL_MAP] = _skill_map(files[K_SKILL_MAP].decode("utf-8"), names)
    return files


def _skill_map(text: str, names: Sequence[str]) -> bytes:
    """Returns the map without the rows of skills that are not copied."""
    kept = []
    for line in text.splitlines():
        match = K_MAP_ROW.match(line)
        if match is None or match[1] in names:
            kept.append(line)
    title, rest = kept[0], kept[1:]
    return ("\n".join([title, "", K_MAP_NOTE.rstrip(), *rest]) + "\n").encode("utf-8")


def _language_skills(language: str) -> list[str]:
    """Returns the skills a language brings beside its code-style skill, from its `skills` file."""
    listed = K_SOURCE / "template" / "languages" / language / "skills"
    return listed.read_text(encoding="utf-8").split() if listed.is_file() else []


def _language_files(languages: Sequence[str]) -> dict[str, bytes]:
    """Returns steps.toml and .gitignore extended by each language, and the files each copies."""
    base = K_SOURCE / "template" / "base"
    steps = (base / "tools" / "steps.toml").read_bytes()
    ignore = (base / ".gitignore").read_bytes()
    for language in languages:
        folder = K_SOURCE / "template" / "languages" / language
        steps += b"\n" + (folder / "steps.toml").read_bytes()
        ignore += (folder / "gitignore").read_bytes()
    copied = {
        key: data
        for language in languages
        for key, data in _tree(K_SOURCE / "template" / "languages" / language / "files", "").items()
    }
    return {**copied, "tools/steps.toml": steps, ".gitignore": ignore}


def _ci_files(languages: Sequence[str]) -> dict[str, bytes]:
    """Returns the workflow with the install lines of each language."""
    install = b"".join(
        (K_SOURCE / "template" / "languages" / language / "ci-install.yml").read_bytes()
        for language in languages
    )
    files = _tree(K_SOURCE / "template" / "ci", "")
    return {key: data.replace(b"{{install}}", install) for key, data in files.items()}


def _tree(folder: Path, prefix: str) -> dict[str, bytes]:
    """Returns the files under a folder, keyed by prefix and relative path."""
    return {
        prefix + path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }


def _notice() -> bytes:
    """Returns the notice naming the source and the outside works its rules draw on."""
    return (
        "# Notices\n\n"
        f"`skills/` and the code under `tools/` come from [SushiSkills]({K_URL}),\n"
        "Copyright (c) 2026-present Mustafa Garip & Sushi Systems, licensed under the Apache\n"
        f"License 2.0; see `skills/LICENSE`. The commit copied from is in `{K_MANIFEST}`.\n\n"
        "`skills/sushiskills/references/skill-map.md` was changed: rows of skills not copied\n"
        "were removed. The licence path in the headers under `tools/` was set to\n"
        "`skills/LICENSE`. `tools/steps.toml` and `tools/README.md` belong to this repository.\n\n"
        "The rules of `skills/humanizer` draw on these works:\n\n"
        "- Wikipedia, \"Signs of AI writing\" (CC BY-SA 4.0),\n"
        "  https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing\n"
        "- GOV.UK A to Z style guide (Open Government Licence v3.0),\n"
        "  https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/style-guides/a-to-z-style-guide/\n"
    ).encode("utf-8")


def main(arguments: Sequence[str]) -> int:
    """Initialises the repository the command line names."""
    parser = argparse.ArgumentParser(description="Initialise a repository from SushiSkills.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--name", help="project name; the folder name by default")
    parser.add_argument("--lang", action="append", default=[], choices=languages_available())
    parser.add_argument("--ci", action="store_true", help="add the GitHub workflow")
    parser.add_argument("--update", action="store_true", help="replace unedited skills and tools")
    options = parser.parse_args(arguments)
    target = options.target.resolve()
    request = Request(
        target,
        options.name or target.name,
        tuple(dict.fromkeys(options.lang)),
        options.ci,
        options.update,
    )
    try:
        written = initialise(request)
    except InitError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"{len(written)} files written to {target}")
    if not request.is_update:
        print("next: git init; git add .; git add --chmod=+x tools/hooks/*;")
        print("      git config core.hooksPath tools/hooks; python -m tools check")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
