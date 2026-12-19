"""Group pages: posts in order, prev/next, series, related posts and tags."""

from __future__ import annotations

import datetime as dt
from collections import Counter

from rynz.content.page import Page, Series


def newest_first(pages: list[Page]) -> list[Page]:
    """Newest sort_date first, then title."""
    return sorted(pages, key=lambda p: (p.sort_date or dt.date.min, p.title.lower()), reverse=True)


def sort_posts(posts: list[Page], by: str) -> list[Page]:
    """Newest first by content.sort (created or updated), then title."""
    for post in posts:
        post.sort_by = by
    return newest_first(posts)


def link_neighbours(posts: list[Page]) -> None:
    """posts are newest first: next = newer, prev = older."""
    for i, post in enumerate(posts):
        post.next = posts[i - 1] if i > 0 else None
        post.prev = posts[i + 1] if i + 1 < len(posts) else None


def link_series(posts: list[Page]) -> None:
    groups: dict[str, list[Page]] = {}
    for post in posts:
        if post.series_name:
            groups.setdefault(post.series_name, []).append(post)
    for name, items in groups.items():
        items.sort(key=lambda p: (p.created or p.updated or dt.date.min, p.title))
        for i, post in enumerate(items):
            post.series = Series(name=name, index=i, items=items)


def link_related(posts: list[Page], limit: int, exclude: set[str]) -> None:
    """Up to `limit` posts sharing the most tags; ties go to the newer post (posts are newest first)."""
    if limit <= 0:
        return
    for post in posts:
        mine = set(post.tags) - exclude
        if not mine:
            continue
        scored = [(len(mine & set(other.tags)), -i, other) for i, other in enumerate(posts)
                  if other is not post and mine & set(other.tags)]
        scored.sort(key=lambda s: (s[0], s[1]), reverse=True)
        post.related = [other for _, _, other in scored[:limit]]


def tag_index(pages: list[Page], exclude: set[str]) -> dict[str, list[Page]]:
    """{tag: pages with it}, tags sorted case-insensitively, pages in the given order."""
    counts = Counter(t for p in pages for t in p.tags if t not in exclude)
    return {tag: [p for p in pages if tag in p.tags] for tag in sorted(counts, key=str.lower)}


def by_year(posts: list[Page]) -> list[tuple[int, list[Page]]]:
    groups: dict[int, list[Page]] = {}
    for post in posts:
        groups.setdefault(post.year or 0, []).append(post)
    return [(year, newest_first(items)) for year, items in sorted(groups.items(), key=lambda g: g[0], reverse=True)]


def home_posts(posts: list[Page], limit: int, pinned_first: bool) -> list[Page]:
    ordered = [p for p in posts if p.pinned] + [p for p in posts if not p.pinned] if pinned_first else list(posts)
    return ordered[:limit] if limit else ordered
