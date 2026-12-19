"""The tags index (list.html, kind "tags") and one page per tag (tag.html)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.collections import by_year
from rynz.plugins.api import PluginAPI
from rynz.render.context import Feed, ListView

NAME = "tags"


def enabled(config: Config) -> bool:
    return bool(config.tags.enabled)


def tag_feed_path(site: Any, tag: str) -> str:
    return f"{site.tag_slug(tag)}.xml"


def register(api: PluginAPI) -> None:
    @api.generator
    def tags(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.tags
        if not site.tags:
            return
        index = ctx.virtual(cfg.path, cfg.title, cfg.description)
        index.updated = site.updated
        rows = [(tag, len(pages), site.tag_url(tag)) for tag, pages in site.tags.items()]
        ctx.listed.append(index)
        yield OutputFile(index.output, ctx.render("list.html", index, ListView("tags", cfg.title, cfg.description,
                                                                               tags=rows)), kind="page")
        per_tag = site.config.feeds.per_tag and site.config.feeds.rss.enabled
        for tag, pages in site.tags.items():
            title = str(cfg.tag_title).replace("{tag}", tag)
            desc = str(cfg.tag_description).replace("{tag}", tag).replace("{count}", str(len(pages)))
            page = ctx.virtual(site.tag_slug(tag), title, desc)
            dated = [p.last_updated for p in pages if p.last_updated]
            page.updated = max(dated) if dated else None
            feed_url = "/" + tag_feed_path(site, tag) if per_tag else ""
            listing = ListView("tag", title, desc, items=list(pages), groups=by_year(pages), tag=tag, feed=feed_url)
            extra = [Feed(f"{site.name}: {tag}", feed_url, "application/rss+xml")] if feed_url else None
            ctx.listed.append(page)
            yield OutputFile(page.output, ctx.render("tag.html", page, listing, extra_feeds=extra), kind="page")
