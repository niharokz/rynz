"""rynz check"""

from __future__ import annotations

import argparse

from rynz.check.engine import Rule, print_report, run_checks
from rynz.cli._common import root
from rynz.config import load
from rynz.errors import RynzError

NAME = "check"
SUMMARY = "check the built site: links, titles, markup, weight…"
DESCRIPTION = """\
Run the rules engine on the built site (run `rynz build` first). Rules have a severity:
errors fail the check, warnings fail it with --strict, notes never do.

rule groups: links · meta · markup · images · weight · content · static
"""
EXAMPLES = """
rynz check
rynz check --strict
rynz check --rule meta --rule links.anchor
rynz check --json > report.json
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("--strict", action="store_true", help="warnings fail the check too")
    p.add_argument("--rule", action="append", metavar="R", help="only run rule R (id or group); repeatable")
    p.add_argument("--json", action="store_true", help="print issues as JSON")


def plugin_rules(cfg: object) -> list[Rule]:
    from rynz.plugins import loader

    api, _ = loader.load(cfg)  # type: ignore[arg-type]
    return [Rule(r.id, r.severity, r.fn, "page", r.plugin) for r in api.check_rules]


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    out = cfg.folder("output")
    if not out.is_dir():
        raise RynzError(f"{cfg.paths.output}/ not found — run `rynz build` first")
    report = run_checks(cfg, out, args.rule, plugin_rules(cfg))
    print_report(report, args.json)
    return 1 if report.failed(args.strict) else 0
