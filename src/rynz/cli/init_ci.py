"""rynz init-ci"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.errors import RynzError

NAME = "init-ci"
SUMMARY = "write a deploy file: GitLab Pages, GitHub Pages, Cloudflare Pages or rsync"
DESCRIPTION = """\
Write a CI/deploy file that builds with full git history (GIT_DEPTH: 0, for git dates),
runs `rynz build --check`, deploys, and pings IndexNow where it applies.
"""
EXAMPLES = """
rynz init-ci gitlab
rynz init-ci github
rynz init-ci cloudflare
rynz init-ci rsync
"""
TEMPLATES = Path(__file__).resolve().parent.parent / "ci"
TARGETS = {
    "gitlab": ("gitlab.yml", ".gitlab-ci.yml"),
    "github": ("github.yml", ".github/workflows/pages.yml"),
    "cloudflare": ("cloudflare.yml", ".gitlab-ci.yml"),
    "rsync": ("rsync.sh", "deploy.sh"),
}


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("target", choices=sorted(TARGETS))
    p.add_argument("--force", action="store_true", help="overwrite an existing file (a .bak copy is kept)")


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    source, name = TARGETS[args.target]
    dest = cfg.root / name
    if dest.exists():
        if not args.force:
            raise RynzError(f"{name} already exists (use --force; the old one is kept as {name}.bak)")
        shutil.copy2(dest, dest.with_name(dest.name + ".bak"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = (TEMPLATES / source).read_text(encoding="utf-8")
    if not cfg.indexnow.enabled and args.target == "gitlab":
        text = text.split("\nindexnow:")[0].replace("  - notify\n", "").rstrip() + "\n"
    dest.write_text(text, encoding="utf-8")
    if source.endswith(".sh"):
        dest.chmod(0o755)
    log.ok(f"wrote {name}")
    return 0
