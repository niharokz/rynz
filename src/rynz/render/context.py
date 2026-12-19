"""The one template context every template gets, so no template has to guess what exists."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from markupsafe import Markup

from rynz.build.site import Site
from rynz.content.page import Page


@dataclass
class Link:
    title: str
    url: str
    current: bool = False


@dataclass
class Feed:
    title: str
    url: str
    type: str


@dataclass
class ListView:
    """What list pages (home, archive, tags, one tag) show."""

    kind: str                                   # home | archive | tags | tag
    title: str
    description: str = ""
    items: list[Page] = field(default_factory=list)
    groups: list[tuple[int, list[Page]]] = field(default_factory=list)
    tag: str = ""
    tags: list[tuple[str, int, str]] = field(default_factory=list)   # (tag, count, url)
    feed: str = ""


@dataclass
class Partials:
    header: str = ""
    footer: str = ""


def menu(items: list[dict[str, Any]], page: Page) -> list[Link]:
    links = []
    for item in items:
        url = str(item["url"])
        current = url == page.url or (url not in ("/", "") and page.url.startswith(url.rstrip("/") + "/"))
        links.append(Link(str(item["title"]), url, current))
    return links


def feeds(site: Site, extra: list[Feed] | None = None) -> list[Feed]:
    cfg = site.config.feeds
    out = []
    if cfg.rss.enabled:
        out.append(Feed(site.name, "/" + cfg.rss.output, "application/rss+xml"))
    if cfg.atom.enabled:
        out.append(Feed(site.name, "/" + cfg.atom.output, "application/atom+xml"))
    if cfg.json.enabled:
        out.append(Feed(site.name, "/" + cfg.json.output, "application/feed+json"))
    return out + (extra or [])


def build(site: Site, page: Page, partials: Partials, listing: ListView | None = None,
          extra_feeds: list[Feed] | None = None, **extra: Any) -> dict[str, Any]:
    nav = site.config.navigation
    return {
        "page": page,
        "site": site,
        "config": site.config,
        "content": Markup(page.html),
        "header": Markup(partials.header),
        "footer": Markup(partials.footer),
        "menu": menu(list(nav.menu), page),
        "footer_menu": menu(list(nav.footer), page),
        "list": listing,
        "feeds": feeds(site, extra_feeds),
        **extra,
    }
