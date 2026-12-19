"""sitemap.xml: every indexable page with lastmod, plus <image:image> entries for local images."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "sitemap"


def enabled(config: Config) -> bool:
    return bool(config.sitemap.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def sitemap(site: Any, ctx: Any) -> Iterator[OutputFile]:
        pages = [site.home, *site.pages, *ctx.listed]
        entries = []
        for page in pages:
            if page is None or page.noindex or page.draft or page.slug == "404":
                continue
            images = [site.absolute(src) for src in page.images if src.startswith("/")] \
                if site.config.sitemap.images else []
            entries.append({"loc": page.permalink, "lastmod": page.last_updated or site.updated,
                            "images": images})
        yield OutputFile("sitemap.xml", ctx.templates.render("rynz/sitemap.xml", entries=entries, site=site))
