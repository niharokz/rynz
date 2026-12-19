"""Content rules: stale pages and published pages linking to drafts."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any
from urllib.parse import urlsplit

from rynz.check.engine import Issue, Rule


def stale(ctx: Any) -> Iterator[Issue]:
    cfg = ctx.config.check.stale
    for page in ctx.content:
        days = page.stale_after or (cfg.after_days if page.slug in cfg.pages else None)
        updated = page.last_updated
        if days and updated and (ctx.today - updated).days > int(days):
            age = (ctx.today - updated).days
            yield Issue("content.stale", f"{page.slug} was last updated {age} days ago (stale after {days})",
                        page.output)


def draft_linked(ctx: Any) -> Iterator[Issue]:
    drafts = {d.url.rstrip("/") or "/": d for d in ctx.drafts}
    if not drafts:
        return
    for facts in ctx.pages:
        for href, line in facts.links:
            path = urlsplit(href).path.rstrip("/")
            if path in drafts:
                yield Issue("content.draft-linked", f"links to the draft {drafts[path].slug}", facts.rel, line)


def static_overlap(ctx: Any) -> Iterator[Issue]:
    """A static file that a feature also generates (the generated one wins)."""
    static = ctx.config.folder("static")
    names = ("humans.txt", ".well-known/security.txt", "robots.txt", "sitemap.xml", "llms.txt", "rss.xml",
             "_headers", "_redirects")
    key = ctx.config.indexnow.key
    for name in (*names, f"{key}.txt" if key else ""):
        if name and (static / name).is_file():
            yield Issue("static.overlap", f"{ctx.config.paths.static}/{name} may be replaced by a generated file",
                        name)


RULES = [
    Rule("content.stale", "warning", stale, scope="site"),
    Rule("content.draft-linked", "error", draft_linked, scope="site"),
    Rule("static.overlap", "info", static_overlap, scope="site"),
]
