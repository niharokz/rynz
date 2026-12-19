"""Write the build to disk safely: a full build goes to a temp folder that is swapped in only on success."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.errors import RynzError

STATE_FILE = "written.json"


def safe_output_dir(cfg: Config, override: str | None = None) -> Path:
    """The output folder, refusing anything a wipe could hurt."""
    root = cfg.root.resolve()
    out = (root / (override or cfg.paths.output)).resolve()
    name = override or cfg.paths.output
    if out == root or root.is_relative_to(out):
        raise RynzError(f"output folder `{name}` is the project itself — refusing to delete it")
    if not out.is_relative_to(root) and override is None:
        raise RynzError(f"output folder `{name}` is outside the project — use --out to build there on purpose")
    if (out / "rynz.yml").exists() or (out / ".git").exists():
        raise RynzError(f"output folder `{name}` contains rynz.yml or .git — refusing to delete it")
    for key in ("content", "templates", "static", "data"):
        src = cfg.folder(key)
        if src == out or src.is_relative_to(out):
            raise RynzError(f"output folder `{name}` would delete your `{key}` folder — choose another paths.output")
    return out


def _write(target: Path, item: OutputFile, compare: bool) -> bool:
    target.parent.mkdir(parents=True, exist_ok=True)
    if item.content is None and item.source is not None:
        if compare and target.exists():
            src, dst = item.source.stat(), target.stat()
            if src.st_size == dst.st_size and int(src.st_mtime) <= int(dst.st_mtime):
                return False
        shutil.copy2(item.source, target)
        return True
    data = item.data()
    if compare and target.exists() and target.stat().st_size == len(data) and target.read_bytes() == data:
        return False
    target.write_bytes(data)
    return True


def write(out: Path, files: dict[str, OutputFile], cache_dir: Path, incremental: bool) -> list[str]:
    """Write all files; returns the paths actually written. Incremental builds also remove stale files."""
    written: list[str] = []
    state = cache_dir / STATE_FILE
    if incremental:
        out.mkdir(parents=True, exist_ok=True)
        for rel, item in sorted(files.items()):
            if _write(out / rel, item, compare=True):
                written.append(rel)
        try:
            previous = set(json.loads(state.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            previous = set()
        for stale in previous - set(files):
            (out / stale).unlink(missing_ok=True)
    else:
        tmp = out.with_name(f".{out.name}.tmp")
        old = out.with_name(f".{out.name}.old")
        for folder in (tmp, old):
            if folder.exists():
                shutil.rmtree(folder)
        tmp.mkdir(parents=True)
        for rel, item in sorted(files.items()):
            _write(tmp / rel, item, compare=False)
            written.append(rel)
        if out.exists():
            out.rename(old)
        tmp.rename(out)
        if old.exists():
            shutil.rmtree(old)
    cache_dir.mkdir(parents=True, exist_ok=True)
    state.write_text(json.dumps(sorted(files)), encoding="utf-8")
    return written
