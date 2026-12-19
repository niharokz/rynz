"""rynz ping"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

from rynz import log
from rynz.cli._common import root
from rynz.config import Config, load
from rynz.content import loader
from rynz.content.urls import assign
from rynz.errors import RynzError
from rynz.features.indexnow import submit

NAME = "ping"
SUMMARY = "tell IndexNow (Bing, Yandex…) which URLs changed"
DESCRIPTION = """\
Submit URLs to IndexNow. Which URLs:
  --all          every URL in the built sitemap
  --since REF    pages whose files changed since a git commit (in GitLab CI this defaults to
                 $CI_COMMIT_BEFORE_SHA), plus the home page, archive and feed
  (neither)      pages whose sitemap <lastmod> changed since the last successful ping,
                 remembered in .rynz/ping.json
Network errors never fail: rynz ping always exits 0 unless the setup is wrong.
"""
EXAMPLES = """
rynz ping --dry-run
rynz ping --all
rynz ping --since HEAD~1 --wait 90     give the host time to publish first
"""
STATE = "ping.json"


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--all", action="store_true", help="submit every URL in the sitemap")
    p.add_argument("--since", metavar="REF", help="submit pages changed since this git commit")
    p.add_argument("--wait", type=int, default=0, metavar="SECONDS", help="sleep first (let the deploy finish)")
    p.add_argument("--dry-run", action="store_true", help="print the URLs, send nothing")


def sitemap(out: Path) -> dict[str, str]:
    path = out / "sitemap.xml"
    if not path.is_file():
        raise RynzError("sitemap.xml not found — run `rynz build` first (with sitemap enabled)")
    text = path.read_text(encoding="utf-8")
    entries = {}
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", block)
        mod = re.search(r"<lastmod>([^<]+)</lastmod>", block)
        if loc:
            entries[loc.group(1)] = mod.group(1) if mod else ""
    return entries


def changed_since(cfg: Config, ref: str, known: set[str]) -> list[str]:
    try:
        done = subprocess.run(["git", "-C", str(cfg.root), "diff", "--name-only", f"{ref}..HEAD"],
                              capture_output=True, text=True, check=False, timeout=60)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RynzError(f"git is needed for --since: {exc}") from exc
    if done.returncode != 0:
        raise RynzError(f"git could not compare with {ref}: {done.stderr.strip()}")
    top = subprocess.run(["git", "-C", str(cfg.root), "rev-parse", "--show-toplevel"], capture_output=True,
                         text=True, check=False).stdout.strip()
    files = {(Path(top) / line).resolve() for line in done.stdout.splitlines() if line.strip()}
    pages, _ = loader.discover(cfg)
    assign(pages, cfg)
    urls = [p.permalink for p in pages if p.source and p.source.resolve() in files and not p.noindex]
    if urls:
        for extra in ("/", f"/{cfg.archive.output}"):
            url = cfg.site.url + extra
            if url in known or url + "/" in known:
                urls.append(url if url in known else url + "/")
    return sorted(u for u in set(urls) if u in known)


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    if not cfg.indexnow.enabled or not cfg.indexnow.key:
        raise RynzError("IndexNow is off — set indexnow.enabled: true and indexnow.key in rynz.yml")
    entries = sitemap(cfg.folder("output"))
    state_path = cfg.root / ".rynz" / STATE
    since = args.since
    if not since and not args.all:
        before = os.environ.get("CI_COMMIT_BEFORE_SHA", "")
        if before and set(before) != {"0"}:
            since = before
    if args.all:
        urls = sorted(entries)
    elif since:
        urls = changed_since(cfg, since, set(entries))
    else:
        try:
            previous = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            previous = {}
        urls = sorted(u for u, mod in entries.items() if previous.get(u) != mod)
    if not urls:
        log.ok("nothing changed — no URLs to submit")
        return 0
    if args.dry_run:
        for url in urls:
            log.plain(url)
        log.info(f"{len(urls)} URLs (dry run, nothing sent)")
        return 0
    if args.wait:
        log.info(f"waiting {args.wait}s for the deploy…")
        time.sleep(args.wait)
    ok, message = submit(cfg, urls)
    if ok:
        log.ok(f"indexnow: {message}")
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(entries, indent=0), encoding="utf-8")
    else:
        log.warn(f"indexnow: {message} (not failing)")
    return 0
