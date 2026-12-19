"""Static files and assets: theme static + site static, the bundled theme stylesheet, and CSS fingerprints."""

from __future__ import annotations

import hashlib
from pathlib import Path, PurePosixPath

from rynz.build.outputs import OutputFile
from rynz.render.theme import Theme

SKIP_NAMES = {".DS_Store", "Thumbs.db", ".gitkeep"}


def _walk(folder: Path) -> list[tuple[str, Path]]:
    if not folder.is_dir():
        return []
    out = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.name not in SKIP_NAMES and "__pycache__" not in path.parts:
            out.append((path.relative_to(folder).as_posix(), path))
    return out


def fingerprinted(name: str, data: bytes) -> str:
    """nss.css → nss.3f2a1c9b.css"""
    digest = hashlib.sha256(data).hexdigest()[:8]
    p = PurePosixPath(name)
    return str(p.with_name(f"{p.stem}.{digest}{p.suffix}"))


def collect(theme: Theme, static_dir: Path, fingerprint: bool, keep_original: bool = False,
            exclude: list[str] | None = None) -> tuple[dict[str, OutputFile], dict[str, str]]:
    """({output path: file}, manifest {logical name: output path}). Site static overrides theme static.

    keep_original also writes each hashed CSS under its plain name; exclude lists paths never hashed.
    """
    skip = {str(p).lstrip("/") for p in exclude or []}
    files: dict[str, OutputFile] = {}
    bundled = set(theme.bundle)
    for rel, path in _walk(theme.static):
        if rel not in bundled:
            files[rel] = OutputFile(rel, source=path, kind="static")
    if theme.stylesheet and theme.bundle:
        files[theme.stylesheet] = OutputFile(theme.stylesheet, content=theme.css(), kind="asset")
    for rel, path in _walk(static_dir):
        files[rel] = OutputFile(rel, source=path, kind="static")
    manifest: dict[str, str] = {}
    for rel in list(files):
        if fingerprint and rel.endswith(".css") and rel not in skip:
            item = files[rel] if keep_original else files.pop(rel)
            hashed = fingerprinted(rel, item.data())
            files[hashed] = OutputFile(hashed, content=item.content, source=item.source, kind="asset")
            manifest[rel] = hashed
        else:
            manifest[rel] = rel
    return files, manifest
