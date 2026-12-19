"""The Page model: one Markdown file (or a virtual page like the archive) and everything rynz knows about it."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

KNOWN_FIELDS = {
    "title", "description", "created", "date", "updated", "tags", "type", "draft", "slug", "template", "image",
    "aliases", "noindex", "nofeed", "toc", "pinned", "series", "summary", "data", "stale_after", "head",
}


@dataclass
class Series:
    name: str
    index: int
    items: list[Page]

    @property
    def prev(self) -> Page | None:
        return self.items[self.index - 1] if self.index > 0 else None

    @property
    def next(self) -> Page | None:
        return self.items[self.index + 1] if self.index + 1 < len(self.items) else None


@dataclass(eq=False)
class Page:
    """Everything templates, features and plugins can read about a page."""

    source: Path | None
    slug: str
    title: str
    body: str = ""
    meta: dict[str, Any] = field(default_factory=dict)
    type: str = "page"                     # post | page | home | list | 404 | redirect
    description: str = ""
    summary: str = ""
    created: dt.date | None = None
    updated: dt.date | None = None
    tags: list[str] = field(default_factory=list)
    draft: bool = False
    template: str | None = None
    image: str = ""
    og_image: str = ""
    aliases: list[str] = field(default_factory=list)
    noindex: bool = False
    nofeed: bool = False
    toc_mode: str = ""                     # true | false | auto; "" = content.toc
    pinned: bool = False
    series_name: str = ""
    data_file: str = ""
    stale_after: int | None = None
    head: str = ""
    sort_by: str = "created"               # content.sort: which date orders and groups this page
    folder: str = ""                       # sub-folder inside content/, e.g. "note"
    extra: dict[str, Any] = field(default_factory=dict)
    # filled in by the build
    url: str = ""
    permalink: str = ""
    output: str = ""
    html: str = ""
    toc: str = ""
    headings: int = 0
    images: list[str] = field(default_factory=list)   # local image srcs in the body
    words: int = 0
    reading_time: int = 0
    prev: Page | None = None
    next: Page | None = None
    series: Series | None = None
    related: list[Page] = field(default_factory=list)
    data: Any = None

    @property
    def last_updated(self) -> dt.date | None:
        return self.updated or self.created

    @property
    def is_post(self) -> bool:
        return self.type == "post"

    @property
    def sort_date(self) -> dt.date | None:
        """The date lists sort and group by (content.sort), with the other date as fallback."""
        if self.sort_by == "updated":
            return self.updated or self.created
        return self.created or self.updated

    @property
    def year(self) -> int | None:
        date = self.sort_date
        return date.year if date else None

    def __repr__(self) -> str:
        return f"<Page {self.slug} ({self.type})>"


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s_]+", "-", text).strip("-") or "untitled"
