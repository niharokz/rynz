"""Themes: find the theme folder, read theme.yml, and bundle its stylesheets into one file."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from rynz.config import Config
from rynz.errors import ConfigError

BUILTIN = Path(__file__).resolve().parent.parent / "themes"


@dataclass
class Theme:
    name: str
    folder: Path
    version: str = ""
    description: str = ""
    stylesheet: str = ""                       # output name of the bundled CSS, e.g. nss.css
    bundle: list[str] = field(default_factory=list)
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def templates(self) -> Path:
        return self.folder / "templates"

    @property
    def static(self) -> Path:
        return self.folder / "static"

    def css(self) -> str:
        """The theme's stylesheets joined in order, plus an accent override if set."""
        parts = []
        for name in self.bundle:
            path = self.static / name
            if not path.is_file():
                raise ConfigError(f"theme {self.name}: stylesheet {name} listed in theme.yml is missing", path)
            parts.append(path.read_text(encoding="utf-8").rstrip() + "\n")
        accent = self.options.get("accent")
        if accent:
            parts.append(f":root{{--nss-accent:{accent}}}\n")
        return "\n".join(parts)


def builtin_names() -> list[str]:
    return sorted(p.name for p in BUILTIN.iterdir() if (p / "theme.yml").is_file())


def load(cfg: Config) -> Theme:
    name = str(cfg.site.theme)
    folder = BUILTIN / name
    if not (folder / "theme.yml").is_file():
        folder = (cfg.root / name).resolve()
    meta_path = folder / "theme.yml"
    if not meta_path.is_file():
        raise ConfigError(f"theme `{name}` not found (built-in: {', '.join(builtin_names())})",
                          cfg.root / "rynz.yml", key="site.theme")
    meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
    options = {**(meta.get("options") or {}), **dict(cfg["theme_options"])}
    return Theme(name=str(meta.get("name", name)), folder=folder, version=str(meta.get("version", "")),
                 description=str(meta.get("description", "")), stylesheet=str(meta.get("stylesheet", "")),
                 bundle=list(meta.get("bundle") or []), options=options)
