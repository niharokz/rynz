"""Data files in data/: YAML and CSV, available as site.data.<name> and page.data."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import yaml

from rynz.errors import ContentError

SUFFIXES = (".yml", ".yaml", ".csv")


def read(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".csv":
        return list(csv.DictReader(text.splitlines()))
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        raise ContentError(f"invalid YAML: {getattr(exc, 'problem', exc)}", path,
                           mark.line + 1 if mark else None) from exc


def load_all(folder: Path) -> dict[str, Any]:
    if not folder.is_dir():
        return {}
    return {p.stem: read(p) for p in sorted(folder.iterdir()) if p.suffix in SUFFIXES and p.is_file()}


def find(folder: Path, name: str) -> Path:
    """A data file by name, with or without extension."""
    for candidate in (folder / name, *(folder / f"{name}{s}" for s in SUFFIXES)):
        if candidate.is_file():
            return candidate
    raise ContentError(f"data file `{name}` not found in {folder.name}/", folder / name)
