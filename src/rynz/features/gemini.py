"""A Gemini capsule of your posts: gem/index.gmi (header + log) and gem/log/<slug>.gmi per post."""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "gemini"
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def enabled(config: Config) -> bool:
    return bool(config.gemini.enabled)


def _plain(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(\*\*|__|\*|_|~~|`)(.+?)\1", r"\2", text)
    return text.strip()


def to_gemtext(markdown: str, site_url: str) -> str:
    """Markdown → gemtext: headings, lists, quotes and code stay; links move to their own => lines."""
    out: list[str] = []
    pending: list[str] = []
    in_code = False

    def flush() -> None:
        if pending:
            out.extend(pending)
            pending.clear()

    def link_url(url: str) -> str:
        return site_url + url if url.startswith("/") else url

    for raw in markdown.splitlines():
        line = raw.rstrip()
        if line.lstrip().startswith(("```", "~~~")):
            flush()
            in_code = not in_code
            out.append("```")
            continue
        if in_code:
            out.append(raw)
            continue
        if not line.strip():
            flush()
            if out and out[-1] != "":
                out.append("")
            continue
        for bang, label, url in LINK_RE.findall(line):
            pending.append(f"=> {link_url(url)} {_plain(label) or ('image' if bang else url)}")
        line = LINK_RE.sub(lambda m: m.group(2), line)
        heading = re.match(r"^(#{1,6})\s+(.*)", line)
        item = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)", line)
        if heading:
            flush()
            out.append(f"{'#' * min(3, len(heading.group(1)))} {_plain(heading.group(2))}")
        elif item:
            out.append(f"* {_plain(item.group(1))}")
        elif line.startswith(">"):
            out.append("> " + _plain(re.sub(r"^>\s?(\[!\w+\]\s*)?", "", line)))
        elif re.match(r"^\s*\|", line):
            if not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
                out.append(" ".join(c.strip() for c in line.strip().strip("|").split("|")))
        elif re.match(r"^\s*(---+|\*\*\*+)\s*$", line):
            out.append("")
        else:
            text = _plain(line)
            if text:
                out.append(text)
    flush()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def register(api: PluginAPI) -> None:
    @api.generator
    def capsule(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.gemini
        header_path = site.config.folder("content") / cfg.header
        header = header_path.read_text(encoding="utf-8").strip() + "\n" if header_path.is_file() \
            else f"# {site.name}\n\n{site.description}\n"
        posts = [p for p in site.posts if not p.noindex]
        base = cfg.output.strip("/")
        log = cfg.log_path.strip("/")
        for post in posts:
            body = to_gemtext(post.body, site.url)
            yield OutputFile(f"{base}/{log}/{post.slug}.gmi",
                             ctx.templates.render("rynz/gemini-post.gmi", page=post, body=body, site=site))
        yield OutputFile(f"{base}/index.gmi", ctx.templates.render("rynz/gemini-index.gmi", header=header,
                                                                   posts=posts, log=log, site=site))
