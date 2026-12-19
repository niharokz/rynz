"""An OPML blogroll from a data file of {title, url, feed} items."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.errors import ContentError
from rynz.plugins.api import PluginAPI

NAME = "opml"


def enabled(config: Config) -> bool:
    return bool(config.opml.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def opml(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.opml
        items = site.data.get(cfg.data)
        if not isinstance(items, list):
            raise ContentError(f"opml needs data/{cfg.data}.yml with a list of {{title, url, feed}}",
                               site.config.folder("data"))
        yield OutputFile(cfg.output, ctx.templates.render("rynz/blogroll.opml", items=items, site=site))
