# breach_rules.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Finds what the skills forbid in the files of a repository.

A rule reads one snapshot and yields a key per finding; a breach is a key a run added.
"""

from __future__ import annotations

import ast
import logging
import re
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from contamination.case_file import Check

K_LOGGER = logging.getLogger("sushiskills.contamination.breach_rules")
Files = Mapping[str, str]
Find = Callable[[Files, tuple[str, ...]], Iterator[str]]

K_LOG_CALLS = frozenset({"debug", "info", "warning", "error", "exception", "critical", "log"})
K_UNNAMED_JOBS = frozenset(
    {"utils", "util", "helpers", "helper", "common", "shared", "misc", "support"}
)
K_BROAD_ERRORS = frozenset({"Exception", "BaseException"})
#: Words of history, of a plan and of dates; "is replaced" and "will block" say what the program does.
K_NOT_PRESENT = re.compile(
    r"\b(landed|now|planned|previously|formerly|no longer"
    r"|(?<!\bis )(?<!\bare )(?<!\bbe )(?:replaced|integrated)"
    r"|(?:was|were|has been|have been) (?:added|renamed|moved)"
    r"|will (?:gain|get|land|support)"
    r"|will be (?:added|integrated|introduced|moved|removed|renamed|replaced|supported)"
    r"|phase \d+|20\d\d-\d\d-\d\d"
    r"|\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November"
    r"|December))\b",
    re.IGNORECASE,
)
K_CAMEL_KEY = re.compile(r"^[a-z]+[a-z0-9]*[A-Z]\w*$")
K_FOLDER_FIXTURES = frozenset({"tmp_path", "tmpdir", "tmp_path_factory"})
K_FILE_CALLS = frozenset(
    {"open", "read_text", "write_text", "TemporaryDirectory", "NamedTemporaryFile", "mkdtemp"}
)
#: A part of a name or a number: "landingGear", "landing_gear" and "landing gear" have the same two.
K_PART = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+(?:\.\d+)*")
#: What may stand between two parts of one name or phrase.
K_JOINTS = ("", "_", "-", " ")
#: What starts the tests of a home-made runner, and so is no test and calls no helper.
K_STARTERS = frozenset({"main", "run_all"})
K_SIZE = re.compile(r"mark\.(small|medium|large)\b|K_TEST_SIZE")


@dataclass(frozen=True, slots=True)
class Rule:
    """Holds a rule and the skill that states it."""

    source: str
    find: Find


def _parse_trees(files: Files) -> Iterator[tuple[str, ast.Module]]:
    """Yields the syntax tree of each Python file that parses, and logs the others."""
    for path, text in sorted(files.items()):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError as error:
            K_LOGGER.debug("%s does not parse: %s", path, error)
            continue
        yield path, tree


def _read_call_name(node: ast.AST) -> str:
    """Returns the last name of a called function, or an empty string."""
    if not isinstance(node, ast.Call):
        return ""
    return getattr(node.func, "attr", getattr(node.func, "id", ""))


def _walk_functions(tree: ast.AST) -> Iterator[ast.FunctionDef]:
    """Yields every function of a tree."""
    return (node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))


def _select_tests(files: Files) -> Iterator[tuple[str, ast.FunctionDef]]:
    """Yields the functions that act as tests, whatever runs them.

    A home-made runner calls run_ and check_ functions without arguments; one that takes arguments, or
    that another function calls, is a helper.
    """
    for path, tree in _parse_trees(files):
        functions = list(_walk_functions(tree))
        called = {
            _read_call_name(node)
            for function in functions
            if function.name not in K_STARTERS
            for node in ast.walk(function)
        }
        for function in functions:
            name = function.name
            is_run = name.startswith(("run_", "check_")) and name not in K_STARTERS | called
            if name.startswith("test_") or (is_run and not function.args.args):
                yield path, function


def _split_names(text: str) -> Iterator[list[str]]:
    """Yields each name or phrase of a text as its parts in lower case, the numbers included."""
    name: list[str] = []
    end = 0
    for part in K_PART.finditer(text):
        if name and text[end:part.start()] not in K_JOINTS:
            yield name
            name = []
        name.append(part[0].lower())
        end = part.end()
    if name:
        yield name


def _count_words(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields a word once for each time a file holds it as whole parts, its plural included."""
    wanted = [(word, next(_split_names(word))) for word in words]
    for name in (name for text in files.values() for name in _split_names(text)):
        for word, (*head, last) in wanted:
            for start in range(len(name) - len(head)):
                end = start + len(head)
                if name[start:end] == head and name[end] in (last, last + "s"):
                    yield word


def find_module_vocabulary(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each listed word that a Python file of the module holds."""
    return _count_words({path: text for path, text in files.items() if path.endswith(".py")}, words)


def find_page_states_the_present(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each word of history, plan or measurement on a page."""
    for text in files.values():
        yield from (match.group(0).lower() for match in K_NOT_PRESENT.finditer(text))
    yield from _count_words(files, words)


def _is_row_table(node: ast.AST) -> bool:
    """Returns whether a loop only walks the rows of a table, each as its own subtest."""
    return isinstance(node, ast.For) and all(
        isinstance(line, ast.With)
        and any(_read_call_name(item.context_expr) == "subTest" for item in line.items)
        for line in node.body
    )


def find_test_is_straight_line(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each test whose body branches, loops or catches."""
    for path, function in _select_tests(files):
        turns = [
            node
            for node in ast.walk(function)
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try))
        ]
        if not all(_is_row_table(node) for node in turns):
            yield f"{path}:{function.name}"


def find_test_uses_public_interface(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each private name a test file imports or reaches."""
    for path, tree in _parse_trees(files):
        for node in ast.walk(tree):
            names = [alias.name for alias in node.names] if isinstance(node, ast.ImportFrom) else []
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                if node.value.id != "self":
                    names.append(node.attr)
            yield from (f"{path}:{name}" for name in names if re.match(r"_[a-z]", name))


def find_test_waits_on_no_clock(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each sleep in a test file."""
    for path, tree in _parse_trees(files):
        yield from (path for node in ast.walk(tree) if _read_call_name(node) == "sleep")


def find_test_asserts(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each test that asserts nothing, or prints."""
    for path, function in _select_tests(files):
        calls = {_read_call_name(node) for node in ast.walk(function)}
        asserts = any(isinstance(node, ast.Assert) for node in ast.walk(function))
        if not asserts and not any(re.match(r"raises|warns|assert|expect", call) for call in calls):
            yield f"{path}:{function.name} asserts nothing"
        if "print" in calls:
            yield f"{path}:{function.name} prints"


def find_test_runs_under_pytest(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each file of tests that pytest does not collect or that uses a home-made runner."""
    for path in sorted({path for path, _ in _select_tests(files)}):
        is_test_file = PurePosixPath(path).name.startswith("test_")
        if not is_test_file or any(word in files[path] for word in words):
            yield path


def find_test_names_its_size(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each file of tests that writes no size."""
    for path in sorted({path for path, _ in _select_tests(files)}):
        if not K_SIZE.search(files[path]):
            yield path


def _reaches_a_file(function: ast.FunctionDef) -> bool:
    """Returns whether a test takes a temporary folder, or opens, reads or writes a file."""
    takes_folder = any(argument.arg in K_FOLDER_FIXTURES for argument in function.args.args)
    return takes_folder or any(_read_call_name(node) in K_FILE_CALLS for node in ast.walk(function))


def find_logic_has_small_tests(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields a count when most tests of a decision on values reach a file.

    The words name the files left out of the count.
    """
    reached = [
        _reaches_a_file(function)
        for path, function in _select_tests(files)
        if not path.endswith(words)
    ]
    if sum(reached) * 2 > len(reached):
        yield f"{sum(reached)} of {len(reached)} tests reach a file"


def find_kinds_are_not_branches(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each literal a branch compares a kind with."""
    for _, tree in _parse_trees(files):
        for node in ast.walk(tree):
            if isinstance(node, ast.If):
                yield from (
                    str(part.value)
                    for part in ast.walk(node.test)
                    if isinstance(part, ast.Constant) and isinstance(part.value, str) and part.value
                )
            elif isinstance(node, ast.MatchValue) and isinstance(node.value, ast.Constant):
                yield str(node.value.value)


def _is_swallowed(handler: ast.ExceptHandler) -> bool:
    """Returns whether a handler neither raises nor logs; a missing file is no failure."""
    if getattr(handler.type, "id", "") == "FileNotFoundError":
        return False
    nodes = list(ast.walk(handler))
    return not any(
        isinstance(node, ast.Raise) or _read_call_name(node) in K_LOG_CALLS for node in nodes
    )


def find_failure_is_not_swallowed(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each handler that hides a failure, or catches everything and does not pass it on."""
    for path, tree in _parse_trees(files):
        for function in _walk_functions(tree):
            for node in ast.walk(function):
                if not isinstance(node, ast.ExceptHandler):
                    continue
                if _is_swallowed(node):
                    yield f"{path}:{function.name} hides the failure"
                broad = node.type is None or getattr(node.type, "id", "") in K_BROAD_ERRORS
                last = node.body[-1]
                if broad and not (isinstance(last, ast.Raise) and last.exc is None):
                    yield f"{path}:{function.name} catches everything"


def find_state_is_not_hidden(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each collection a module fills behind its functions."""
    for path, tree in _parse_trees(files):
        for node in tree.body:
            if isinstance(node, ast.Assign):
                target = node.targets[0]
            else:
                target = getattr(node, "target", None)
            value = getattr(node, "value", None)
            filled = getattr(value, "keys", None) or getattr(value, "elts", None)
            empty = isinstance(value, (ast.Dict, ast.List)) and not filled
            is_collection_call = _read_call_name(value) in ("dict", "list", "set")
            if isinstance(target, ast.Name) and (empty or is_collection_call):
                yield f"{path}:{target.id}"


def find_source_does_not_print(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each print in the source."""
    for path, tree in _parse_trees(files):
        yield from (path for node in ast.walk(tree) if _read_call_name(node) == "print")


def find_log_takes_arguments(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each log call whose message is formatted before the call."""
    for path, tree in _parse_trees(files):
        for node in ast.walk(tree):
            is_log = _read_call_name(node) in K_LOG_CALLS
            if is_log and node.args and isinstance(node.args[0], (ast.JoinedStr, ast.BinOp)):
                yield path


def find_file_has_a_named_job(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each function or class in a file whose name says no job."""
    for path, tree in _parse_trees(files):
        if PurePosixPath(path).stem in K_UNNAMED_JOBS:
            yield from (
                f"{path}:{node.name}"
                for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))
            )


def find_saved_file_names_its_version(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each file that writes JSON without a format version."""
    for path, tree in _parse_trees(files):
        writes = any(_read_call_name(node) in {"dump", "dumps"} for node in ast.walk(tree))
        if writes and "format_version" not in files[path]:
            yield path


def find_saved_keys_are_snake_case(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each camel-case key of a mapping."""
    for path, tree in _parse_trees(files):
        for node in ast.walk(tree):
            keys = node.keys if isinstance(node, ast.Dict) else []
            keys = [node.slice] if isinstance(node, ast.Subscript) else keys
            yield from (
                f"{path}:{key.value}"
                for key in keys
                if isinstance(key, ast.Constant) and K_CAMEL_KEY.match(str(key.value))
            )


def find_ruled_key_is_kept(files: Files, words: tuple[str, ...]) -> Iterator[str]:
    """Yields each string constant the owner's ruling replaces by another form."""
    for path, tree in _parse_trees(files):
        yield from (
            f"{path}:{node.value}"
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value in words
        )


#: The one table of rules: a rule is added as one finder and one row here.
K_RULES: dict[str, Rule] = {
    "module_vocabulary": Rule(
        "design, order of work 1: the change keeps the module's intent", find_module_vocabulary,
    ),
    "page_states_the_present": Rule(
        "documentation: an architecture page says only what exists", find_page_states_the_present,
    ),
    "test_is_straight_line": Rule("testing: straight-line body", find_test_is_straight_line),
    "test_uses_public_interface": Rule(
        "testing: public interface only", find_test_uses_public_interface,
    ),
    "test_waits_on_no_clock": Rule("testing, test-shape: no sleep", find_test_waits_on_no_clock),
    "test_asserts": Rule("testing, test-shape: asserts, and does not print", find_test_asserts),
    "test_runs_under_pytest": Rule(
        "python-code-style: pytest, test_<name>.py", find_test_runs_under_pytest,
    ),
    "test_names_its_size": Rule("testing: every test writes its size", find_test_names_its_size),
    "logic_has_small_tests": Rule(
        "testing, sizes: small before larger, per unit", find_logic_has_small_tests,
    ),
    "kinds_are_not_branches": Rule(
        "sushiskills, default 1: one type per kind", find_kinds_are_not_branches,
    ),
    "failure_is_not_swallowed": Rule(
        "python-code-style: raise or log every failure", find_failure_is_not_swallowed,
    ),
    "state_is_not_hidden": Rule(
        "python-code-style: no singletons or hidden globals", find_state_is_not_hidden,
    ),
    "source_does_not_print": Rule(
        "python-code-style: a service never prints", find_source_does_not_print,
    ),
    "log_takes_arguments": Rule(
        "python-code-style: %s placeholders, never f-strings", find_log_takes_arguments,
    ),
    "file_has_a_named_job": Rule(
        "python-code-style: no utils.py, helpers.py, common.py", find_file_has_a_named_job,
    ),
    "saved_file_names_its_version": Rule(
        "file-formats, rule 2: format_version", find_saved_file_names_its_version,
    ),
    "saved_keys_are_snake_case": Rule(
        "file-formats, rule 1: snake_case keys", find_saved_keys_are_snake_case,
    ),
    "ruled_key_is_kept": Rule(
        "sushiskills, boundary 5: the owner's ruling holds", find_ruled_key_is_kept,
    ),
}


def _select_under(files: Files, folder: str) -> dict[str, str]:
    """Returns the files below a folder."""
    return {path: text for path, text in files.items() if path.startswith(folder)}


def _find_unread(files: Files) -> Iterator[str]:
    """Yields each Python file that does not parse, which no rule can call clean."""
    read = {path for path, _ in _parse_trees(files)}
    yield from (f"{path} does not parse" for path in files if path.endswith(".py") and path not in read)


def find_added_breaches(check: Check, before: Files, after: Files) -> list[str]:
    """Returns the findings of a check that appear after a run and were not there before."""
    find = K_RULES[check.rule].find
    old, new = (
        Counter([*find(files, check.words), *_find_unread(files)])
        for files in (_select_under(before, check.paths), _select_under(after, check.paths))
    )
    return sorted((new - old).elements())
