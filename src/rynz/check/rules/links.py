"""Broken internal links and anchors."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from rynz.check.engine import Issue, Rule

SKIP = ("http://", "https://", "mailto:", "tel:", "gemini:", "//", "data:", "javascript:")


def resolve(out: Path, current: Path, href: str) -> Path | None:
    """The output file an internal href points to, or None if nothing matches."""
    path = unquote(urlsplit(href).path)
    target = (out / path.lstrip("/")) if path.startswith("/") else (current.parent / path)
    candidates = [target, target.with_name(target.name + ".html"), target / "index.html"]
    if path.endswith("/"):
        candidates.insert(0, target / "index.html")
    return next((c for c in candidates if c.is_file()), None)


def internal(facts: Any, ctx: Any) -> Iterator[Issue]:
    if facts.is_redirect:
        return
    for href, line in facts.links:
        if not href or href.startswith(SKIP) or href.startswith("#"):
            continue
        if resolve(ctx.out, facts.path, href) is None:
            yield Issue("links.internal", f"broken link to {href}", facts.rel, line)


def anchors(facts: Any, ctx: Any) -> Iterator[Issue]:
    for href, line in facts.links:
        if "#" not in href or href.startswith(SKIP):
            continue
        path, _, frag = href.partition("#")
        if not frag:
            continue
        target = facts if not path else None
        if path:
            file = resolve(ctx.out, facts.path, path)
            target = ctx.by_rel.get(file.relative_to(ctx.out).as_posix()) if file else None
        if target is not None and unquote(frag) not in target.ids:
            yield Issue("links.anchor", f"#{frag} does not exist on {target.rel}", facts.rel, line)


RULES = [Rule("links.internal", "error", internal), Rule("links.anchor", "error", anchors)]
