"""rynz config"""

from __future__ import annotations

import argparse

import yaml

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.config.explain import explain, reference_markdown
from rynz.errors import RynzError

NAME = "config"
SUMMARY = "show the merged config, explain a key, or validate"
DESCRIPTION = """\
Print rynz.yml merged with every default, explain what a key does, or just validate.
"""
EXAMPLES = """
rynz config
rynz config --explain seo.og_image
rynz config --explain feeds
rynz config --validate
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--explain", metavar="KEY", help="describe a key or section")
    p.add_argument("--validate", action="store_true", help="only validate; exit 1 on problems")
    p.add_argument("--reference", action="store_true", help="print the full reference as Markdown")


def run(args: argparse.Namespace) -> int:
    if args.explain:
        try:
            log.plain(explain(args.explain))
        except KeyError as exc:
            raise RynzError(f"no config key `{args.explain}` — run `rynz config` to see them all") from exc
        return 0
    if args.reference:
        log.plain(reference_markdown())
        return 0
    cfg = load(root(args))
    if args.validate:
        log.ok("rynz.yml is valid")
        return 0
    log.plain(yaml.safe_dump(cfg.to_dict(), sort_keys=False, allow_unicode=True).rstrip())
    return 0
