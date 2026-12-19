"""Redirect old URLs (a page's `aliases:`). Writes HTML redirect pages unless the host reads _redirects."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.page import Page
from rynz.content.urls import output_for
from rynz.plugins.api import PluginAPI

NAME = "redirects"


def enabled(config: Config) -> bool:
    return bool(config.redirects.enabled)


def pairs(site: Any) -> list[tuple[str, Page]]:
    """(old path, target page) for every alias."""
    out = []
    for page in site.pages:
        for alias in page.aliases:
            out.append(("/" + alias.strip().lstrip("/"), page))
    return out


def register(api: PluginAPI) -> None:
    @api.generator
    def redirect_pages(site: Any, ctx: Any) -> Iterator[OutputFile]:
        if site.config.hosting.target != "none":
            return  # the host's _redirects file handles them (see hosting.py)
        for alias, page in pairs(site):
            path = alias.strip("/")
            output = path if path.endswith(".html") else output_for(path, site.config.content.urls)[0]
            stub = Page(source=None, slug=path, title=page.title, type="redirect", noindex=True)
            yield OutputFile(output, ctx.templates.render("rynz/redirect.html", page=stub, target=page, site=site))
