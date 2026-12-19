"""Terminal output. Never writes files; colour only on a TTY unless --no-color or NO_COLOR."""

from __future__ import annotations

import os
import sys
from typing import TextIO

QUIET, NORMAL, VERBOSE = 0, 1, 2


class _State:
    level: int = NORMAL
    color: bool | None = None


_state = _State()


def configure(level: int = NORMAL, color: bool | None = None) -> None:
    _state.level = level
    _state.color = color


def _use_color(stream: TextIO) -> bool:
    if _state.color is not None:
        return _state.color
    return "NO_COLOR" not in os.environ and hasattr(stream, "isatty") and stream.isatty()


def _out(code: str, label: str, message: str, stream: TextIO | None = None) -> None:
    stream = stream or sys.stdout
    if _use_color(stream) and label:
        label = f"\033[{code}m{label}\033[0m"
    print(f"{label} {message}" if label else message, file=stream)


def info(message: str) -> None:
    if _state.level >= NORMAL:
        _out("", "", message)


def ok(message: str) -> None:
    if _state.level >= NORMAL:
        _out("32", "✓", message)


def warn(message: str) -> None:
    _out("33", "!", message, sys.stderr)


def error(message: str) -> None:
    _out("31", "✗", message, sys.stderr)


def debug(message: str) -> None:
    if _state.level >= VERBOSE:
        _out("2", "·", message)


def plain(message: str) -> None:
    """Always printed: data the user asked for (config dumps, JSON)."""
    print(message)
