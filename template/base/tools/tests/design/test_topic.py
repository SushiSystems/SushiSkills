# test_topic.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests reading a design topic and finding the topic that owns a path (conformance row C7)."""

from __future__ import annotations

import unittest

from tools.design.topic import Topic, owner_of

K_TEST_SIZE = "small"


def topic(name: str, modules: str) -> Topic:
    """Returns a topic with a status and a Modules line."""
    lines = (f"# {name}", "", "**Status:** Open — P1 planned", f"**Modules:** {modules}")
    return Topic(name, f"docs/design/{name}/README.md", lines)


class TopicTest(unittest.TestCase):
    """Tests Topic and owner_of."""

    def test_fields_are_read_from_their_lines(self) -> None:
        """Reads the status and the module paths without code marks."""
        read = topic("AUDIO", "`source/audio`, `source/mixer/`")

        self.assertEqual(
            ("Open — P1 planned", ("source/audio", "source/mixer")), (read.status, read.modules)
        )

    def test_owner_is_the_topic_of_the_deepest_module(self) -> None:
        """Gives a path to the topic naming the deeper of two modules that hold it."""
        topics = [
            topic("ENGINE", "`source`"),
            topic("AUDIO", "`source/audio`"),
            topic("NONE", "none"),
        ]

        paths = ("source/audio/mix.py", ".\\source\\audio\\", "source/x.py", "docs/a.md")
        found = [owner_of(topics, path) for path in paths]

        names = [t.name if t else None for t in found]
        self.assertEqual(["AUDIO", "AUDIO", "ENGINE", None], names)
