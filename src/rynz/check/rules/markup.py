"""Markup purity and structure: no class/style/executable script, <html lang>, heading order."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.check.engine import Issue, Rule


def forbidden(facts: Any, ctx: Any) -> Iterator[Issue]:
    banned = set(ctx.config.check.forbid)
    for kind, detail, line in facts.forbidden:
        if kind in banned:
            yield Issue("markup.forbidden", f"{kind} is not allowed: {detail}", facts.rel, line)


def lang(facts: Any, ctx: Any) -> Iterator[Issue]:
    if not facts.lang and not facts.is_redirect:
        yield Issue("markup.lang", "<html> has no lang attribute", facts.rel)


def heading_order(facts: Any, ctx: Any) -> Iterator[Issue]:
    levels = facts.headings
    h1s = [line for level, line in levels if level == 1]
    if len(h1s) > 2:  # the header logo h1 plus the page title is fine
        yield Issue("markup.heading-order", f"{len(h1s)} <h1> elements", facts.rel, h1s[2])
    previous = 0
    for level, line in levels:
        if previous and level > previous + 1:
            yield Issue("markup.heading-order", f"<h{level}> follows <h{previous}> (skipped a level)", facts.rel, line)
            break
        previous = level


RULES = [
    Rule("markup.forbidden", "error", forbidden),
    Rule("markup.lang", "error", lang),
    Rule("markup.heading-order", "warning", heading_order),
]
