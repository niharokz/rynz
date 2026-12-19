"""The archive page: every post grouped by year (list.html, list.kind == "archive")."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.collections import by_year
from rynz.plugins.api import PluginAPI
from rynz.render.context import ListView

NAME = "archive"


def enabled(config: Config) -> bool:
    return bool(config.archive.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def archive(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.archive
        page = ctx.virtual(cfg.output, cfg.title, cfg.description)
        page.updated = site.updated
        listing = ListView("archive", cfg.title, cfg.description, items=list(site.posts),
                           groups=by_year(site.posts))
        ctx.listed.append(page)
        yield OutputFile(page.output, ctx.render("list.html", page, listing), kind="page")
