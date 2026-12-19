"""Titles and meta descriptions: missing, duplicate, too short or too long."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from typing import Any

from rynz.check.engine import Issue, Rule


def _indexable(ctx: Any) -> list[Any]:
    return [f for f in ctx.pages if not f.noindex and not f.is_redirect]


def title_missing(facts: Any, ctx: Any) -> Iterator[Issue]:
    if not facts.title and not facts.is_redirect:
        yield Issue("meta.title-missing", "page has no <title>", facts.rel)


def title_length(facts: Any, ctx: Any) -> Iterator[Issue]:
    low, high = ctx.config.check.title_length
    if facts.noindex or facts.is_redirect or not facts.title:
        return
    if facts.rel == "index.html" and facts.title == ctx.config.site.name:
        return  # the home <title> is site.name by design
    n = len(facts.title)
    if not low <= n <= high:
        yield Issue("meta.title-length", f"title is {n} characters (want {low}–{high}): {facts.title!r}", facts.rel)


def description_missing(facts: Any, ctx: Any) -> Iterator[Issue]:
    if not facts.noindex and not facts.is_redirect and not facts.description:
        yield Issue("meta.description-missing", "page has no meta description", facts.rel)


def description_length(facts: Any, ctx: Any) -> Iterator[Issue]:
    low, high = ctx.config.check.description_length
    if facts.noindex or facts.is_redirect or not facts.description:
        return
    n = len(facts.description)
    if not low <= n <= high:
        yield Issue("meta.description-length", f"description is {n} characters (want {low}–{high})", facts.rel)


def duplicates(ctx: Any) -> Iterator[Issue]:
    for field, rule in (("title", "meta.title-duplicate"), ("description", "meta.description-duplicate")):
        seen: dict[str, list[str]] = defaultdict(list)
        for facts in _indexable(ctx):
            value = getattr(facts, field)
            if value:
                seen[value].append(facts.rel)
        for files in seen.values():
            if len(files) > 1:
                yield Issue(rule, f"same {field} on {len(files)} pages: {', '.join(files[:4])}", files[0])


RULES = [
    Rule("meta.title-missing", "error", title_missing),
    Rule("meta.title-length", "warning", title_length),
    Rule("meta.description-missing", "warning", description_missing),
    Rule("meta.description-length", "warning", description_length),
    Rule("meta.duplicates", "warning", duplicates, scope="site"),
]
