"""The one place Markdown becomes HTML: markdown2, then rynz's post-processors in a fixed order."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import markdown2

from rynz.config import Config
from rynz.markdown import blocks, images, links


@dataclass
class Rendered:
    html: str
    toc: str
    headings: int
    images: list[str] = field(default_factory=list)


class Renderer:
    def __init__(self, cfg: Config, static_dirs: list[Path], resolve: Callable[[str], str | None]):
        self.cfg = cfg
        md = cfg["markdown"]
        extras = {name: None for name in md["extras"]}
        # keep fenced code plain and tagged with its language; rynz highlights it without classes
        extras.setdefault("highlightjs-lang", None)
        extras.setdefault("header-ids", None)
        self.extras = extras
        self.static_dirs = static_dirs
        self.resolve = resolve

    def render(self, text: str, source: Path | None = None, anchors: bool | None = None) -> Rendered:
        """anchors: None = markdown.anchors; False for partials; markdown.anchors_on_home for _index.md."""
        md = self.cfg["markdown"]
        result = markdown2.markdown(text, extras=self.extras)
        out = str(result)
        toc = getattr(result, "toc_html", None) or ""
        out = blocks.code_blocks(out, md["highlight"])
        out = blocks.strip_class_style(out)
        out = blocks.footnotes(out)
        toc = blocks.strip_class_style(toc)
        if md["callouts"]:
            out = blocks.callouts(out)
        if md["figures"]:
            out = blocks.figures(out)
        if md["anchors"] if anchors is None else anchors:
            out = blocks.anchors(out)
        out, seen = images.process(out, self.static_dirs, source.parent if source else None)
        ext = md["external_links"]
        out = links.rewrite(out, self.cfg.site.url, self.resolve, md["rewrite_links"], ext["rel"], ext["mark"])
        toc = links.rewrite(toc, "", lambda _: None, False, "", False)
        return Rendered(html=out.strip() + "\n", toc=toc.strip(), headings=blocks.count_headings(out), images=seen)


def word_count(markdown_text: str) -> int:
    text = re.sub(r"```.*?```", " ", markdown_text, flags=re.S)
    text = re.sub(r"<[^>]+>|[#*_>`\[\]()!|-]", " ", text)
    return len(text.split())
