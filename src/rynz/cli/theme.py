"""rynz theme"""

from __future__ import annotations

import argparse
import shutil

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.errors import RynzError
from rynz.render.theme import BUILTIN, builtin_names
from rynz.render.theme import load as load_theme

NAME = "theme"
SUMMARY = "list themes, show the current one, or eject a template to override it"
DESCRIPTION = """\
list   built-in themes
show   the site's theme: version, templates, options
eject  copy a theme template (or a rynz/ partial) into templates/ so you can change it
"""
EXAMPLES = """
rynz theme list
rynz theme show
rynz theme eject post.html
rynz theme eject rynz/head.html
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("action", choices=("list", "show", "eject"))
    p.add_argument("file", nargs="?", help="template to eject, e.g. post.html or rynz/meta.html")
    p.add_argument("--force", action="store_true", help="overwrite an existing override")


def run(args: argparse.Namespace) -> int:
    if args.action == "list":
        for name in builtin_names():
            log.plain(f"{name}  (built-in)  {BUILTIN / name}")
        return 0
    cfg = load(root(args))
    theme = load_theme(cfg)
    if args.action == "show":
        log.plain(f"{theme.name} {theme.version}  {theme.folder}")
        log.plain(f"  {theme.description}")
        log.plain("  templates: " + ", ".join(sorted(p.name for p in theme.templates.glob("*.html"))))
        log.plain(f"  stylesheet: {theme.stylesheet} = {' + '.join(theme.bundle)}")
        for key, value in theme.options.items():
            log.plain(f"  option {key}: {value!r}")
        return 0
    if not args.file:
        raise RynzError("which template? e.g. `rynz theme eject post.html`")
    from rynz.render.env import BUILTIN_TEMPLATES

    source = next((d / args.file for d in (theme.templates, BUILTIN_TEMPLATES) if (d / args.file).is_file()), None)
    if source is None:
        raise RynzError(f"`{args.file}` is not a template of the {theme.name} theme or a rynz/ partial")
    dest = cfg.folder("templates") / args.file
    if dest.exists() and not args.force:
        raise RynzError(f"{dest.relative_to(cfg.root)} already exists (use --force to overwrite)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    log.ok(f"copied {args.file} to {dest.relative_to(cfg.root)} — it now overrides the theme's version")
    return 0
