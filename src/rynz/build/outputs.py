"""OutputFile: one file the build will write, either from content in memory or copied from a source path."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from rynz.errors import RynzError


@dataclass
class OutputFile:
    path: str                          # relative, posix, inside the output folder
    content: str | bytes | None = None
    source: Path | None = None         # copy this file when content is None
    kind: str = "generated"            # generated | static | page | asset

    def __post_init__(self) -> None:
        self.path = clean_path(self.path)

    def data(self) -> bytes:
        if self.content is not None:
            return self.content.encode("utf-8") if isinstance(self.content, str) else self.content
        if self.source is None:
            return b""
        return self.source.read_bytes()

    def size(self) -> int:
        if self.content is None and self.source is not None:
            return self.source.stat().st_size
        return len(self.data())


def clean_path(path: str) -> str:
    p = PurePosixPath(str(path).replace("\\", "/").lstrip("/"))
    if not p.parts or ".." in p.parts:
        raise RynzError(f"refusing to write outside the output folder: {path!r}")
    return str(p)
