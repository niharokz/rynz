"""robots.txt with an AI crawler policy: allow, search-only (block training crawlers) or block."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "robots"
AGENTS_FILE = Path(__file__).resolve().parent.parent / "data" / "ai_agents.yml"


def enabled(config: Config) -> bool:
    return bool(config.robots.enabled)


def agents() -> dict[str, list[str]]:
    """{"training": [...], "search": [...]} from the packaged data file."""
    data = yaml.safe_load(AGENTS_FILE.read_text(encoding="utf-8")) or {}
    return {"training": list(data.get("training") or []), "search": list(data.get("search") or [])}


def register(api: PluginAPI) -> None:
    @api.generator
    def robots(site: Any, ctx: Any) -> Iterator[OutputFile]:
        mode = site.config.robots.ai
        lists = agents()
        blocked = lists["training"] if mode == "search-only" else lists["training"] + lists["search"] \
            if mode == "block" else []
        allowed = lists["search"] if mode == "search-only" else []
        if mode == "allow" and site.config.robots.list_ai:
            allowed = lists["training"] + lists["search"]
        yield OutputFile("robots.txt", ctx.templates.render("rynz/robots.txt", site=site, mode=mode, blocked=blocked,
                                                            allowed=allowed))
