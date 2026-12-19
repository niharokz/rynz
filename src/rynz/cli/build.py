"""rynz build"""

from __future__ import annotations

import argparse
import shutil

from rynz import log
from rynz.build.pipeline import CACHE_DIR, Builder, report
from rynz.cli._common import root
from rynz.config import load

NAME = "build"
SUMMARY = "build the site into public/"
DESCRIPTION = """\
Build the site: Markdown from content/, templates from templates/ and the theme,
static files from static/, and every feature switched on in rynz.yml.
A full build writes to a temporary folder and swaps it in only when it succeeds.
"""
EXAMPLES = """
rynz build
rynz build --drafts --out preview
rynz build --check            build, then run `rynz check`
rynz build --clean            also drop the .rynz/ cache first
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--drafts", action="store_true", default=None, help="include drafts (draft: true)")
    p.add_argument("--incremental", action="store_true", help="only write changed files; keep the output folder")
    p.add_argument("--check", action="store_true", help="run `rynz check` after building")
    p.add_argument("--strict", action="store_true", help="with --check: warnings fail the build too")
    p.add_argument("--out", metavar="DIR", help="build into DIR instead of paths.output")
    p.add_argument("--clean", action="store_true", help="remove the .rynz/ cache before building")


def run(args: argparse.Namespace) -> int:
    folder = root(args)
    if args.clean:
        cfg = load(folder)
        shutil.rmtree(cfg.root / CACHE_DIR, ignore_errors=True)
    result = Builder(folder, drafts=args.drafts, incremental=args.incremental, out=args.out).build()
    report(result, show_overlaps=not args.check)  # with --check, the static.overlap rule reports them
    if args.check:
        from rynz.check.engine import print_report, run_checks

        report_ = run_checks(result.site.config, result.out)
        print_report(report_)
        if report_.failed(args.strict):
            log.error("checks failed")
            return 1
    return 0
