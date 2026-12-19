"""rynz images"""

from __future__ import annotations

import argparse

from rynz import images, log
from rynz.build.pipeline import Builder, report
from rynz.cli._common import root
from rynz.config import load
from rynz.errors import RynzError

NAME = "images"
SUMMARY = "make icons from your logo, or warm the OG card / WebP caches (needs rynz[images])"
DESCRIPTION = """\
--icons  write favicon.ico, icon-192.png, icon-512.png and apple-touch-icon.png into static/
         from site.logo (a PNG, JPEG or WebP; SVG logos need a PNG copy)
--og     build the site with seo.og_image: auto to (re)draw every OG card
--webp   build the site to (re)make every responsive WebP copy
Cards and WebP copies are normally made by `rynz build`; this command is a shortcut.
"""
EXAMPLES = """
rynz images --icons
rynz images --og --webp
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--icons", action="store_true", help="write the favicon set into static/")
    p.add_argument("--og", action="store_true", help="draw OG cards")
    p.add_argument("--webp", action="store_true", help="make responsive WebP copies")
    p.add_argument("--force", action="store_true", help="overwrite existing icons")


def run(args: argparse.Namespace) -> int:
    if not images.available():
        raise RynzError("Pillow is not installed — pip install 'rynz[images]'")
    cfg = load(root(args))
    if not (args.icons or args.og or args.webp):
        raise RynzError("choose --icons, --og and/or --webp")
    if args.icons:
        from rynz.images.icons import make

        if not cfg.site.logo:
            raise RynzError("set site.logo in rynz.yml first (a PNG, JPEG or WebP in static/)")
        logo = cfg.folder("static") / cfg.site.logo.lstrip("/")
        if not logo.is_file() or logo.suffix.lower() == ".svg":
            raise RynzError(f"{logo.name}: need a PNG, JPEG or WebP logo in {cfg.paths.static}/")
        for name, data in make(logo).items():
            dest = cfg.folder("static") / name
            if dest.exists() and not args.force:
                log.info(f"kept {cfg.paths.static}/{name} (exists; --force overwrites)")
                continue
            dest.write_bytes(data)
            log.ok(f"wrote {cfg.paths.static}/{name}")
    if args.og or args.webp:
        result = Builder(cfg.root, incremental=True).build()
        report(result)
        cards = sum(1 for p in result.files if p.startswith("og/"))
        webp = sum(1 for p in result.files if p.endswith(".webp"))
        if args.og and cfg.seo.og_image != "auto":
            log.warn("seo.og_image is not auto, so no OG cards are drawn")
        log.ok(f"{cards} OG cards, {webp} WebP copies")
    return 0
