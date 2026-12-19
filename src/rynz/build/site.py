"""The Site object templates, features and plugins work with."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Any

from rynz import __version__
from rynz.config import Config
from rynz.content.page import Page, slugify
from rynz.content.urls import output_for


@dataclass
class Site:
    config: Config
    pages: list[Page]                                  # every published page (posts and pages)
    posts: list[Page] = field(default_factory=list)    # posts only, newest first
    tags: dict[str, list[Page]] = field(default_factory=dict)
    data: dict[str, Any] = field(default_factory=dict)
    home: Page | None = None
    drafts: list[Page] = field(default_factory=list)   # not published (unless built with --drafts)
    build_date: dt.date = field(default_factory=dt.date.today)
    version: str = __version__

    # identity, straight from config.site
    @property
    def title(self) -> str:
        return str(self.config.site.title)

    @property
    def name(self) -> str:
        return str(self.config.site.name)

    @property
    def url(self) -> str:
        return str(self.config.site.url)

    @property
    def description(self) -> str:
        return str(self.config.site.description)

    @property
    def language(self) -> str:
        return str(self.config.site.language)

    @property
    def author(self) -> Config:
        author: Config = self.config.site.author
        return author

    @property
    def logo(self) -> str:
        return str(self.config.site.logo)

    @property
    def generator(self) -> str:
        return f"rynz {self.version}"

    @property
    def updated(self) -> dt.date | None:
        """Newest last_updated over posts: a stable build date for feeds."""
        dates = [p.last_updated for p in self.posts if p.last_updated]
        return max(dates) if dates else None

    @property
    def only_pages(self) -> list[Page]:
        return [p for p in self.pages if p.type == "page"]

    def page(self, slug: str) -> Page | None:
        return next((p for p in self.pages if p.slug == slug), None)

    def tag_slug(self, tag: str) -> str:
        return f"{self.config.tags.path}/{slugify(tag)}"

    def tag_url(self, tag: str) -> str:
        return output_for(self.tag_slug(tag), self.config.content.urls)[1]

    def absolute(self, path: str) -> str:
        """A site-relative path (/x) as a full URL."""
        if path.startswith(("http://", "https://")):
            return path
        return self.url + ("/" + path.lstrip("/") if path not in ("", "/") else "/")
