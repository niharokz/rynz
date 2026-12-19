"""Page weight: HTML plus its local stylesheets against check.max_page_kb."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any
from urllib.parse import urlsplit

from rynz.check.engine import Issue, Rule


def page_weight(facts: Any, ctx: Any) -> Iterator[Issue]:
    total = facts.size
    for href in facts.stylesheets:
        path = urlsplit(href).path
        if path.startswith("/"):
            css = ctx.out / path.lstrip("/")
            if css.is_file():
                total += css.stat().st_size
    limit = int(ctx.config.check.max_page_kb) * 1024
    if total > limit:
        yield Issue("weight.page", f"HTML + CSS is {total // 1024} KB (budget {ctx.config.check.max_page_kb} KB)",
                    facts.rel)


RULES = [Rule("weight.page", "warning", page_weight)]
