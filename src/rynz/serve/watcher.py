"""A dependency-free file watcher: compare modification times every second."""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path

from rynz import log

IGNORE_PARTS = {".git", "__pycache__", ".venv", "node_modules"}


class Watcher:
    def __init__(self, root: Path, skip: list[Path]):
        self.root = root
        self.skip = [p.resolve() for p in skip]
        self.state = self.snapshot()

    def snapshot(self) -> dict[Path, int]:
        state: dict[Path, int] = {}
        for path in self.root.rglob("*"):
            if IGNORE_PARTS & set(path.parts) or any(path.is_relative_to(s) for s in self.skip):
                continue
            if path.name.startswith((".#", "~")) or path.name.endswith(("~", ".swp", ".tmp")):
                continue
            try:
                if path.is_file():
                    state[path] = path.stat().st_mtime_ns
            except OSError:
                continue
        return state

    def changed(self) -> list[Path]:
        now = self.snapshot()
        diff = [p for p in set(now) | set(self.state) if now.get(p) != self.state.get(p)]
        self.state = now
        return diff

    def loop(self, on_change: Callable[[], object], stop: threading.Event, interval: float = 1.0) -> None:
        while not stop.wait(interval):
            files = self.changed()
            if files:
                names = ", ".join(str(p.relative_to(self.root)) for p in files[:3])
                log.info(f"changed: {names}{' …' if len(files) > 3 else ''}")
                on_change()
