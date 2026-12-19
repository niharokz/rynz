"""Feeds: RSS 2.0 (with content:encoded and an optional XSL stylesheet), Atom, JSON Feed and per-tag RSS."""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.page import Page
from rynz.features.tags import tag_feed_path
from rynz.plugins.api import PluginAPI
from rynz.render.filters import absolutize, rfc3339

NAME = "feed"


def enabled(config: Config) -> bool:
    f = config.feeds
    return bool(f.rss.enabled or f.atom.enabled or f.json.enabled)


def feed_posts(site: Any, pages: list[Page] | None = None) -> list[Page]:
    posts = [p for p in (pages if pages is not None else site.posts) if p.is_post and not p.nofeed and not p.noindex]
    limit = site.config.feeds.rss.limit
    return posts[:limit] if limit else posts


def json_feed(site: Any, posts: list[Page], path: str) -> str:
    items = []
    for post in posts:
        item: dict[str, Any] = {"id": post.permalink, "url": post.permalink, "title": post.title,
                                "content_html": absolutize(post.html, site.url), "summary": post.description,
                                "tags": [t for t in post.tags if t not in site.config.tags.exclude]}
        if post.created:
            item["date_published"] = rfc3339(post.created)
        if post.last_updated:
            item["date_modified"] = rfc3339(post.last_updated)
        items.append(item)
    feed: dict[str, Any] = {"version": "https://jsonfeed.org/version/1.1", "title": site.name,
                            "home_page_url": site.url + "/", "feed_url": site.absolute(path),
                            "description": site.description, "language": site.language, "items": items}
    if site.author.name:
        feed["authors"] = [{"name": site.author.name, "url": site.absolute(site.author.url or "/")}]
    if site.logo:
        feed["icon"] = site.absolute(site.logo)
    return json.dumps(feed, ensure_ascii=False, indent=1) + "\n"


def register(api: PluginAPI) -> None:
    @api.generator
    def feeds(site: Any, ctx: Any) -> Iterator[OutputFile]:
        f = site.config.feeds
        posts = feed_posts(site)
        env = ctx.templates
        common = {"site": site, "config": site.config, "asset": env.env.globals["asset"],
                  "stylesheet": ctx.theme.stylesheet}
        if f.rss.enabled:
            yield OutputFile(f.rss.output, env.render("rynz/feed.xml", posts=posts, path=f.rss.output,
                                                      title=site.name, **common))
            if f.rss.stylesheet:
                yield OutputFile("feed.xsl", env.render("rynz/feed.xsl", **common))
            if f.per_tag:
                for tag, pages in site.tags.items():
                    path = tag_feed_path(site, tag)
                    yield OutputFile(path, env.render("rynz/feed.xml", posts=feed_posts(site, pages), path=path,
                                                      title=f"{site.name}: {tag}", **common))
        if f.atom.enabled:
            yield OutputFile(f.atom.output, env.render("rynz/atom.xml", posts=posts, path=f.atom.output, **common))
        if f.json.enabled:
            yield OutputFile(f.json.output, json_feed(site, posts, f.json.output))
