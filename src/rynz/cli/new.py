"""rynz new"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from rynz import log
from rynz.errors import RynzError
from rynz.render.theme import builtin_names

NAME = "new"
SUMMARY = "create a new site"
DESCRIPTION = """\
Create a site folder with rynz.yml, sample content in content/note/, a home page,
a data file, a footer partial and a .gitignore that keeps public/ and .rynz/ out of git.
"""
EXAMPLES = """
rynz new my-site
rynz new blog --title "Ada's notes"
"""
SCAFFOLD = Path(__file__).resolve().parent.parent / "scaffold" / "site"
TEXT_SUFFIXES = (".md", ".yml", ".yaml", ".txt")


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("folder", help="folder to create (must be empty or missing)")
    p.add_argument("--title", help="site title (default: the folder name)")
    p.add_argument("--theme", default="nss", choices=builtin_names(), help="theme (default: nss)")


def run(args: argparse.Namespace) -> int:
    target = (Path(getattr(args, "dir", ".")) / args.folder).resolve()
    if target.exists() and any(target.iterdir()):
        raise RynzError(f"{target} is not empty — choose a new folder")
    title = args.title or target.name
    for src in sorted(SCAFFOLD.rglob("*")):
        rel = src.relative_to(SCAFFOLD)
        dest = target / (".gitignore" if rel.as_posix() == "gitignore" else rel)
        if src.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix in TEXT_SUFFIXES or src.name == "gitignore":
            text = src.read_text(encoding="utf-8").replace("{{ title }}", title)
            if args.theme != "nss" and src.name == "rynz.yml":
                text = text.replace("  language: en\n", f"  language: en\n  theme: {args.theme}\n")
            dest.write_text(text, encoding="utf-8")
        else:
            shutil.copy2(src, dest)
    (target / "static").mkdir(exist_ok=True)
    log.ok(f"created {target}")
    log.info(f"next:  cd {args.folder} && rynz serve")
    return 0
