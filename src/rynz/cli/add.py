"""rynz add"""

from __future__ import annotations

import argparse
from pathlib import Path

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.content.page import slugify
from rynz.errors import RynzError

NAME = "add"
SUMMARY = "start a new post or page as a draft"
DESCRIPTION = """\
Create content/note/<slug>.md with full frontmatter and length hints for the title and
description, marked `draft: true` so it is only built with --drafts or by `rynz serve`.
"""
EXAMPLES = """
rynz add post "Hardening sshd on a home server"
rynz add page "Uses" --slug uses
"""
TEMPLATE = Path(__file__).resolve().parent.parent / "scaffold" / "note.md"


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("type", choices=("post", "page"), help="post (dated, in feeds) or page")
    p.add_argument("title", help="the title, in quotes")
    p.add_argument("--slug", help="file name / URL (default: from the title)")
    p.add_argument("--folder", default="note", help="folder inside content/ (default: note)")


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    slug = args.slug or slugify(args.title)
    path = cfg.folder("content") / args.folder / f"{slug}.md"
    if path.exists():
        raise RynzError(f"{path.relative_to(cfg.root)} already exists")
    tmin, tmax = cfg.check.title_length
    dmin, dmax = cfg.check.description_length
    title = args.title.replace('"', '\\"')
    text = TEMPLATE.read_text(encoding="utf-8")
    for key, value in {"title": f'"{title}"', "type": args.type, "title_len": str(len(args.title)),
                       "title_min": str(tmin), "title_max": str(tmax), "desc_min": str(dmin),
                       "desc_max": str(dmax)}.items():
        text = text.replace("{{ " + key + " }}", value)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    log.ok(f"created {path.relative_to(cfg.root)}")
    if not tmin <= len(args.title) <= tmax:
        log.warn(f"title is {len(args.title)} characters; search engines prefer {tmin}–{tmax}")
    return 0
