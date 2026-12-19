"""/humans.txt: who made the site and with what."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "humans_txt"


def enabled(config: Config) -> bool:
    return bool(config.humans_txt.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def humans(site: Any, ctx: Any) -> Iterator[OutputFile]:
        yield OutputFile("humans.txt", ctx.templates.render("rynz/humans.txt", site=site,
                                                            extra=site.config.humans_txt.extra))
