"""Small HTML helpers shared by the post-processors. Regex based: rynz only post-processes its own markdown2 output."""

from __future__ import annotations

import re
from collections.abc import Callable

PRE_RE = re.compile(r"<pre\b[^>]*>.*?</pre>", re.S)
ATTR_RE = re.compile(r'([\w:-]+)(?:\s*=\s*"([^"]*)")?')


def outside_pre(text: str, fn: Callable[[str], str]) -> str:
    """Apply fn to everything except <pre> blocks, so code samples are never rewritten."""
    out, pos = [], 0
    for match in PRE_RE.finditer(text):
        out.append(fn(text[pos:match.start()]))
        out.append(match.group())
        pos = match.end()
    out.append(fn(text[pos:]))
    return "".join(out)


def parse_attrs(raw: str) -> dict[str, str]:
    return {name: value or "" for name, value in ATTR_RE.findall(raw)}


def render_attrs(attrs: dict[str, str]) -> str:
    return "".join(f' {k}="{v}"' if v != "" or k in ("alt",) else f" {k}" for k, v in attrs.items())


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)
