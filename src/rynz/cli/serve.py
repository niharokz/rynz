"""rynz serve"""

from __future__ import annotations

import argparse

from rynz.cli._common import root
from rynz.config import load

NAME = "serve"
SUMMARY = "preview the site locally and rebuild on save"
DESCRIPTION = """\
Build the site (drafts included, marked "draft"), serve it with clean URLs and rebuild
when a file changes. Binds to 127.0.0.1 by default, so only this computer can open it.
With --host 0.0.0.0 it lists every address it is reachable at and warns you.
Nothing is injected into pages: refresh the browser after a rebuild.
"""
EXAMPLES = """
rynz serve
rynz serve --port 8000 --open
rynz serve --host 0.0.0.0        share with your phone on the same network
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--host", help="address to bind (default: serve.host, 127.0.0.1)")
    p.add_argument("--port", type=int, help="port (default: serve.port, 5555)")
    p.add_argument("--no-drafts", action="store_true", help="hide drafts")
    p.add_argument("--no-watch", action="store_true", help="don't rebuild on changes")
    p.add_argument("--open", action="store_true", help="open the site in your browser")


def run(args: argparse.Namespace) -> int:
    from rynz.serve.server import serve

    folder = root(args)
    cfg = load(folder)
    serve(cfg.root, args.host or cfg.serve.host, args.port or cfg.serve.port, drafts=not args.no_drafts,
          watch=not args.no_watch, open_browser=args.open)
    return 0
