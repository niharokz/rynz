"""rynz migrate"""

from __future__ import annotations

import argparse
import subprocess

import yaml

from rynz import log
from rynz.cli._common import root
from rynz.config.migrate_v20 import plan
from rynz.content.frontmatter import dump
from rynz.errors import RynzError

NAME = "migrate"
SUMMARY = "upgrade a rynz 2.0 site to 2.1 in one step"
DESCRIPTION = """\
Convert config.yml to rynz.yml, move home/header/footer into content/_index.md and
content/_partials/, update frontmatter (subtitle → description, date → updated, the posts tag →
type: post) and switch site scripts (llms, IndexNow, gem.py) to built-in features.
Nothing is deleted: files you no longer need are listed at the end. Run with --dry-run first.
The git working tree must be clean (or pass --force), so `git diff` shows exactly what changed.
"""
EXAMPLES = """
rynz migrate --dry-run
rynz migrate
"""
HEADER = "# rynz.yml — migrated from rynz 2.0 config.yml. `rynz config` shows every setting.\n\n"


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--from", dest="source", default="2.0", choices=("2.0",), help="version to migrate from")
    p.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    p.add_argument("--force", action="store_true", help="run even with uncommitted git changes")


def _dirty(folder: object) -> bool:
    try:
        out = subprocess.run(["git", "-C", str(folder), "status", "--porcelain"], capture_output=True, text=True,
                             check=False, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0 and bool(out.stdout.strip())


def run(args: argparse.Namespace) -> int:
    folder = root(args)
    if (folder / "rynz.yml").exists():
        raise RynzError("rynz.yml already exists — this site is already on 2.1")
    if not (folder / "config.yml").is_file():
        raise RynzError("no config.yml here — run migrate in a rynz 2.0 site folder")
    if not args.dry_run and not args.force and _dirty(folder):
        raise RynzError("uncommitted changes — commit or stash them first (or use --force)")
    p = plan(folder)
    rel = lambda path: path.relative_to(folder).as_posix()  # noqa: E731
    log.info("rynz.yml" + (" (would write)" if args.dry_run else ""))
    for line in yaml.safe_dump(p.config, sort_keys=False, allow_unicode=True).splitlines():
        log.debug("  " + line)
    for move in p.moves:
        log.info(f"move   {rel(move.src)} → {rel(move.dest)}")
    for path in p.new_files:
        log.info(f"create {rel(path)}")
    for rw in p.rewrites:
        log.info(f"edit   {rel(rw.path)}: {', '.join(rw.changes)}")
    if not args.dry_run:
        (folder / "rynz.yml").write_text(HEADER + yaml.safe_dump(p.config, sort_keys=False, allow_unicode=True),
                                         encoding="utf-8")
        (folder / "config.yml").unlink()
        for move in p.moves:
            move.dest.parent.mkdir(parents=True, exist_ok=True)
            move.src.rename(move.dest)
        for path, text in p.new_files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        for rw in p.rewrites:
            rw.path.write_text(dump(rw.meta, rw.body), encoding="utf-8")
        cache = folder / ".rynz-cache.json"
        if cache.exists():
            cache.unlink()
        ignore = folder / ".gitignore"
        lines = ignore.read_text(encoding="utf-8").splitlines() if ignore.exists() else []
        missing = [entry for entry in ("public/", ".rynz/") if entry.rstrip("/") not in
                   {line.strip().rstrip("/") for line in lines}]
        if missing:
            ignore.write_text("\n".join([*lines, *missing]) + "\n", encoding="utf-8")
    for note in p.notes:
        log.info(f"note   {note}")
    if p.leftovers:
        log.info("no longer needed (delete when you've checked the new build):")
        for item in p.leftovers:
            log.info(f"  - {item}")
    if args.dry_run:
        log.ok("dry run: nothing changed")
    else:
        log.ok("migrated — next: rynz build --check, then compare public/ with the old site")
    return 0
