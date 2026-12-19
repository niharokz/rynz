"""rynz plugins"""

from __future__ import annotations

import argparse

from rynz import log
from rynz.cli._common import root
from rynz.config import load
from rynz.plugins import loader

NAME = "plugins"
SUMMARY = "list built-in features and plugins with their on/off state"
DESCRIPTION = "Show every built-in feature and loaded plugin, and whether it is switched on in rynz.yml."
EXAMPLES = """
rynz plugins list
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    p.add_argument("action", nargs="?", default="list", choices=("list",), help="list (default)")


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    _, found = loader.load(cfg)
    width = max(len(f.name) for f in found)
    for item in found:
        state = "on " if item.enabled else "off"
        log.plain(f"{state}  {item.name.ljust(width)}  {item.kind}  {item.source}")
    return 0
