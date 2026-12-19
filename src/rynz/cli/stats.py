"""rynz stats"""

from __future__ import annotations

import argparse
from collections import Counter

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.content import loader
from rynz.markdown import word_count

NAME = "stats"
SUMMARY = "posts, pages, words, tags and page weights"
DESCRIPTION = "Count the site's content and, if it has been built, list the heaviest pages."
EXAMPLES = """
rynz stats
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    pass


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    pages, drafts = loader.discover(cfg)
    posts = [p for p in pages if p.is_post]
    words = sum(word_count(p.body) for p in pages)
    tags = Counter(t for p in pages for t in p.tags if t not in cfg.tags.exclude)
    log.plain(f"posts   {len(posts)}")
    log.plain(f"pages   {len(pages) - len(posts)}")
    log.plain(f"drafts  {len(drafts)}")
    log.plain(f"words   {words:,} ({words // max(1, len(pages)):,} per note)")
    log.plain(f"tags    {len(tags)}" + (": " + ", ".join(f"{t} {n}" for t, n in tags.most_common(8)) if tags else ""))
    out = cfg.folder("output")
    if out.is_dir():
        html = sorted(out.rglob("*.html"), key=lambda p: p.stat().st_size, reverse=True)
        total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
        log.plain(f"output  {len(html)} HTML files, {total / 1024:,.0f} KB in total")
        for path in html[:5]:
            log.plain(f"        {path.stat().st_size / 1024:6.1f} KB  {path.relative_to(out)}")
    return 0
