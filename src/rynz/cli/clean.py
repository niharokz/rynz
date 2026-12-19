"""rynz clean"""

from __future__ import annotations

import argparse
import shutil

from rynz import log
from rynz.build.pipeline import CACHE_DIR
from rynz.build.writer import safe_output_dir
from rynz.cli._common import root
from rynz.config import load

NAME = "clean"
SUMMARY = "remove public/ and the .rynz/ cache"
DESCRIPTION = "Delete the build output and rynz's cache folder. Your sources are never touched."
EXAMPLES = """
rynz clean
"""


def add_arguments(p: argparse.ArgumentParser) -> None:
    pass


def run(args: argparse.Namespace) -> int:
    cfg = load(root(args))
    for folder in (safe_output_dir(cfg), cfg.root / CACHE_DIR):
        if folder.exists():
            shutil.rmtree(folder)
            log.ok(f"removed {folder.relative_to(cfg.root)}/")
    return 0
