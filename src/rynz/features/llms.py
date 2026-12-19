"""llms.txt (https://llmstxt.org): a Markdown map of the site for AI tools, plus llms-full.txt with every post."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "llms"


def enabled(config: Config) -> bool:
    return bool(config.llms.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def llms(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.llms
        about = [p for p in (site.page(slug) for slug in cfg.about) if p is not None and not p.noindex]
        posts = [p for p in site.posts if not p.noindex]
        common = {"site": site, "config": site.config, "about": about, "posts": posts}
        yield OutputFile("llms.txt", ctx.templates.render("rynz/llms.txt", **common))
        if cfg.full:
            yield OutputFile("llms-full.txt", ctx.templates.render("rynz/llms-full.txt", **common))
