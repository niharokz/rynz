"""Images: alt text and file size."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any
from urllib.parse import unquote, urlsplit

from rynz.check.engine import Issue, Rule


def alt(facts: Any, ctx: Any) -> Iterator[Issue]:
    if not ctx.config.check.require_alt:
        return
    for src, text, line in facts.images:
        if text is None:
            yield Issue("images.alt", f"image without alt: {src}", facts.rel, line)


def size(ctx: Any) -> Iterator[Issue]:
    limit = int(ctx.config.images.max_kb) * 1024
    seen: set[str] = set()
    for facts in ctx.pages:
        for src, _, line in facts.images:
            path = unquote(urlsplit(src).path)
            if not path.startswith("/") or path in seen:
                continue
            seen.add(path)
            file = ctx.out / path.lstrip("/")
            if file.is_file() and file.stat().st_size > limit:
                kb = file.stat().st_size // 1024
                yield Issue("images.size", f"{path} is {kb} KB (limit {ctx.config.images.max_kb} KB)", facts.rel, line)


RULES = [Rule("images.alt", "error", alt), Rule("images.size", "warning", size, scope="site")]
