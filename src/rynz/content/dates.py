"""Fill in created/updated dates from git (one batched `git log`), the file's mtime, or nothing.

Frontmatter always wins. Results are cached in .rynz/dates.json, keyed by HEAD, so builds stay fast.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path

from rynz import log
from rynz.config import Config
from rynz.content.page import Page

CACHE_NAME = "dates.json"


def _git(root: Path, *args: str) -> str | None:
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=60,
                              check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def git_history(root: Path, folder: Path, cache_dir: Path) -> tuple[Path | None, dict[str, tuple[str, str]]]:
    """(repo top, {path relative to the repo: (first commit date, last commit date)}) for files under folder."""
    top = _git(root, "rev-parse", "--show-toplevel")
    head = _git(root, "rev-parse", "HEAD")
    if not top or not head:
        return None, {}
    top_path = Path(top.strip()).resolve()
    if (_git(root, "rev-parse", "--is-shallow-repository") or "").strip() == "true":
        log.warn("shallow git clone: created dates may be wrong (set GIT_DEPTH: 0 in CI)")
    cache = cache_dir / CACHE_NAME
    try:
        stored = json.loads(cache.read_text(encoding="utf-8"))
        if stored.get("head") == head.strip() and stored.get("folder") == str(folder):
            return top_path, {k: (v[0], v[1]) for k, v in stored["files"].items()}
    except (OSError, ValueError, KeyError):
        pass
    out = _git(root, "log", "--format=%x00%cs", "--name-only", "--no-renames", "--", str(folder))
    files: dict[str, tuple[str, str]] = {}
    date = ""
    for line in (out or "").splitlines():
        if line.startswith("\x00"):
            date = line[1:].strip()
        elif line.strip():
            _first, last = files.get(line, (date, date))
            files[line] = (date, last)  # log is newest first: keep overwriting "first", keep the first "last"
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"head": head.strip(), "folder": str(folder), "files": files}), encoding="utf-8")
    except OSError:
        pass
    return top_path, files


def _dirty(root: Path, folder: Path) -> set[str]:
    out = _git(root, "status", "--porcelain", "--", str(folder)) or ""
    return {line[3:].strip().strip('"') for line in out.splitlines() if len(line) > 3}


def apply(pages: list[Page], cfg: Config, cache_dir: Path) -> None:
    """Set page.created/updated where the frontmatter left them empty."""
    source = cfg.dates.source
    if source == "frontmatter":
        return
    history: dict[str, tuple[str, str]] = {}
    dirty: set[str] = set()
    top: Path | None = None
    if source == "git":
        folder = cfg.folder("content")
        top, history = git_history(cfg.root, folder, cache_dir)
        if top is not None:
            dirty = _dirty(cfg.root, folder)
    for page in pages:
        if page.source is None:
            continue
        mtime = dt.date.fromtimestamp(page.source.stat().st_mtime)
        created = updated = None
        if top is not None:
            rel = page.source.resolve().relative_to(top).as_posix()
            if rel in history:
                first, last = history[rel]
                created, updated = dt.date.fromisoformat(first), dt.date.fromisoformat(last)
            if rel in dirty or rel not in history:
                updated = mtime
                created = created or mtime
        else:
            created, updated = created or mtime, mtime
        page.created = page.created or created
        page.updated = page.updated or updated
