"""One HTML parse per built page, collecting the facts every check rule needs."""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path


@dataclass
class Facts:
    path: Path                     # file inside the output folder
    rel: str                       # path relative to the output folder
    size: int = 0
    lang: str = ""
    title: str = ""
    description: str | None = None
    noindex: bool = False
    is_redirect: bool = False
    links: list[tuple[str, int]] = field(default_factory=list)       # (href, line)
    ids: set[str] = field(default_factory=set)
    images: list[tuple[str, str | None, int]] = field(default_factory=list)  # (src, alt, line)
    headings: list[tuple[int, int]] = field(default_factory=list)  # (level, line)
    stylesheets: list[str] = field(default_factory=list)
    forbidden: list[tuple[str, str, int]] = field(default_factory=list)   # (kind, detail, line)


class _Parser(HTMLParser):
    def __init__(self, facts: Facts) -> None:
        super().__init__(convert_charrefs=True)
        self.f = facts
        self.in_title = False
        self.in_head = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        line = self.getpos()[0]
        for name in ("class", "style"):
            if name in a:
                self.f.forbidden.append((name, f"<{tag} {name}=\"{a[name][:40]}\">", line))
        if tag == "script" and a.get("type", "").lower() != "application/ld+json":
            self.f.forbidden.append(("script", f"<script{' src=' + a['src'] if a.get('src') else ''}>", line))
        if any(k.startswith("on") for k in a):
            self.f.forbidden.append(("script", f"<{tag}> with an on… event attribute", line))
        if tag == "html":
            self.f.lang = a.get("lang", "")
        elif tag == "head":
            self.in_head = True
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.f.description = a.get("content", "")
            elif name == "robots" and "noindex" in a.get("content", ""):
                self.f.noindex = True
            elif a.get("http-equiv", "").lower() == "refresh":
                self.f.is_redirect = True
        elif tag == "link" and "stylesheet" in a.get("rel", "") and a.get("href"):
            self.f.stylesheets.append(a["href"])
        elif tag == "a" and "href" in a:
            self.f.links.append((a["href"], line))
        elif tag == "img":
            self.f.images.append((a.get("src", ""), a.get("alt") if "alt" in a else None, line))
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.f.headings.append((int(tag[1]), line))
        if "id" in a:
            self.f.ids.add(a["id"])
        if tag == "a" and "name" in a:
            self.f.ids.add(a["name"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "head":
            self.in_head = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.f.title += data


def parse(path: Path, out: Path) -> Facts:
    data = path.read_bytes()
    facts = Facts(path=path, rel=path.relative_to(out).as_posix(), size=len(data))
    parser = _Parser(facts)
    parser.feed(data.decode("utf-8", "replace"))
    facts.title = " ".join(facts.title.split())
    return facts
