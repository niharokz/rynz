"""Link rewriting: .md and .html links to site URLs, absolute self-links to relative, rel on external links."""

from __future__ import annotations

import re
from collections.abc import Callable

from rynz.markdown.html_utils import outside_pre, parse_attrs, render_attrs

A_RE = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.S)


def rewrite(text: str, site_url: str, resolve: Callable[[str], str | None], rewrite_links: bool,
            rel: str, mark: bool) -> str:
    """resolve(path) maps a local target like `vim.md` or `/vim.html` to its URL (or None to leave it)."""
    host = site_url.rstrip("/")

    def repl(match: re.Match[str]) -> str:
        attrs = parse_attrs(match.group(1))
        inner = match.group(2)
        href = attrs.get("href", "")
        if rewrite_links and href:
            if host and (href == host or href.startswith(host + "/")):
                href = href[len(host):] or "/"
            if not href.startswith(("http://", "https://", "mailto:", "tel:", "#", "//", "gemini:")):
                path, _, frag = href.partition("#")
                target = resolve(path) if path.endswith((".md", ".html")) else None
                if target:
                    href = target + (f"#{frag}" if frag else "")
            attrs["href"] = href
        if href.startswith(("http://", "https://", "//")):
            if rel and "rel" not in attrs:
                attrs["rel"] = rel
            if mark and not inner.endswith("↗"):
                inner += " ↗"
        return f"<a{render_attrs(attrs)}>{inner}</a>"

    return outside_pre(text, lambda part: A_RE.sub(repl, part))
