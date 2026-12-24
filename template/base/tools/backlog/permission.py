# permission.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Asks the owner on their screen whether an entry may be opened, so no agent answers for them."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

#: The priorities that need the owner's permission (the `backlog` skill, step 4).
K_ASKED_PRIORITIES = ("P2", "P3")
K_WAIT_MS = 55_000


def ask_owner(
    question: str, wait_ms: int = K_WAIT_MS, open_window: Callable[[], Any] | None = None
) -> bool:
    """Returns whether the owner allows the entry; no window and no answer both mean no.

    Args:
        wait_ms: How long the window waits before it closes itself.
        open_window: Returns the window to ask in; a new Tk window by default.
    """
    try:
        import tkinter
    except ImportError:
        return False
    try:
        window = (open_window or tkinter.Tk)()
    except (RuntimeError, tkinter.TclError):
        return False
    answers: list[bool] = []

    def answer(allowed: bool) -> None:
        """Keeps the answer and closes the window."""
        answers.append(allowed)
        window.destroy()

    window.title("Backlog: your permission")
    window.attributes("-topmost", True)
    tkinter.Label(window, text=question, wraplength=520, justify="left", padx=16, pady=16).pack()
    tkinter.Button(window, text="Allow", command=lambda: answer(True)).pack(side="left", padx=16)
    tkinter.Button(window, text="Refuse", command=lambda: answer(False)).pack(side="right", padx=16)
    window.after(wait_ms, lambda: answer(False))
    window.mainloop()
    return answers == [True]
