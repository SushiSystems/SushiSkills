# conftest.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Gives every test the timeout of its size, and fails collection for a test with no size.

A size is ``pytest.mark.small``, ``medium`` or ``large`` on the test's class, or as ``pytestmark``
on its file (the ``testing`` skill, ``references/sizes.md``). The timeout ends a hung case.
"""

from __future__ import annotations

import pytest

K_TIMEOUTS = {"small": 1.0, "medium": 10.0, "large": 120.0}


def pytest_configure(config: pytest.Config) -> None:
    """Registers the three size markers."""
    for size, seconds in K_TIMEOUTS.items():
        config.addinivalue_line("markers", f"{size}: a {size} test, ended after {seconds:g} s")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Adds the timeout of each test's size and its size to the report; raises for one without."""
    unsized = []
    for item in items:
        sizes = [size for size in K_TIMEOUTS if item.get_closest_marker(size) is not None]
        if len(sizes) != 1:
            unsized.append(item.nodeid)
            continue
        item.add_marker(pytest.mark.timeout(K_TIMEOUTS[sizes[0]]))
        item.user_properties.append(("size", sizes[0]))
    if unsized:
        raise pytest.UsageError("tests without exactly one size: " + ", ".join(unsized))
