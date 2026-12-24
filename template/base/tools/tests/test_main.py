# test_main.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that `python -m tools` hands a command on and refuses one it does not have."""

from __future__ import annotations

import contextlib
import io
import unittest

from tools.__main__ import main, use_utf8

K_TEST_SIZE = "small"


class MainTest(unittest.TestCase):
    """Tests main."""

    def test_no_or_unknown_command_prints_the_usage(self) -> None:
        """Exits 2 and names the usage."""
        for arguments in ([], ["nothing"]):
            with self.subTest(arguments=arguments):
                error = io.StringIO()
                with contextlib.redirect_stderr(error):
                    code = main(arguments)

                self.assertEqual((2, True), (code, error.getvalue().startswith("usage:")))

    def test_console_stream_writes_a_title_its_code_page_lacks(self) -> None:
        """Writes a Turkish capital through a stream opened in cp1252."""
        written = io.BytesIO()
        stream = io.TextIOWrapper(written, encoding="cp1252")

        use_utf8(stream)
        stream.write("\u0130")
        stream.flush()

        self.assertEqual("\u0130".encode("utf-8"), written.getvalue())
