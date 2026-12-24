# test_permission.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests asking the owner before a backlog entry is opened, without a screen."""

from __future__ import annotations

import unittest
from collections.abc import Callable
from typing import Any
from unittest import mock

from tools.backlog.permission import ask_owner

K_TEST_SIZE = "medium"


class Window:
    """Stands for a Tk window: its main loop presses one button, or lets the wait run out."""

    def __init__(self, press: str) -> None:
        """Keeps the button to press, empty for no answer."""
        self.press = press
        self.buttons: dict[str, Callable[[], None]] = {}
        self.timeout: Callable[[], None] = lambda: None

    def after(self, wait_ms: int, call: Callable[[], None]) -> None:
        """Keeps what runs when the wait is over."""
        self.timeout = call

    def mainloop(self) -> None:
        """Presses the button, or times out."""
        self.buttons.get(self.press, self.timeout)()

    def __getattr__(self, name: str) -> Callable[..., None]:
        """Accepts every other window call."""
        return lambda *arguments, **options: None


class Button:
    """Stands for a button: registers its command with its window."""

    def __init__(self, window: Window, text: str, command: Callable[[], None], **_: Any) -> None:
        """Adds the command under the button's text."""
        window.buttons[text] = command

    def pack(self, **_: Any) -> None:
        """Places nothing."""


class AskOwnerTest(unittest.TestCase):
    """Tests ask_owner."""

    def answer(self, press: str) -> bool:
        """Returns the answer when the owner presses a button."""
        with mock.patch("tkinter.Button", Button), mock.patch("tkinter.Label"):
            return ask_owner("Open it?", open_window=lambda: Window(press))

    def test_only_allow_means_yes(self) -> None:
        """Takes Allow as yes, and Refuse and silence as no."""
        self.assertEqual(
            [True, False, False], [self.answer(press) for press in ("Allow", "Refuse", "")]
        )

    def test_no_window_means_no(self) -> None:
        """Refuses on a machine that can open none."""

        def fail() -> None:
            raise RuntimeError("no display")

        self.assertFalse(ask_owner("Open it?", open_window=fail))
