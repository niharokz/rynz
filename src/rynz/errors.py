"""Errors rynz shows to people: always a file, optionally a line and key, and a plain message."""

from __future__ import annotations

from pathlib import Path


class RynzError(Exception):
    """A problem the user can fix. Printed without a traceback."""

    def __init__(self, message: str, path: Path | str | None = None, line: int | None = None,
                 key: str | None = None):
        super().__init__(message)
        self.message = message
        self.path = Path(path) if path else None
        self.line = line
        self.key = key

    def where(self) -> str:
        if not self.path:
            return ""
        place = self.path.name if self.path.is_absolute() else str(self.path)
        return f"{place}:{self.line}" if self.line else place

    def __str__(self) -> str:
        parts = [p for p in (self.where(), self.key) if p]
        prefix = "  ".join(parts)
        return f"{prefix}  {self.message}" if prefix else self.message


class ConfigError(RynzError):
    """rynz.yml is missing, unreadable or has a wrong value."""


class ContentError(RynzError):
    """A Markdown file has bad frontmatter or a clashing slug."""


class BuildError(RynzError):
    """One or more errors collected during a build."""

    def __init__(self, errors: list[RynzError]):
        self.errors = errors
        count = len(errors)
        super().__init__(f"build failed with {count} error{'s' if count != 1 else ''}")
