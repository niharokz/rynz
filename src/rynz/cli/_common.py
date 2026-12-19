"""Shared CLI pieces: global flags, the help formatter and how a command module looks."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Protocol


class Command(Protocol):
    NAME: str
    SUMMARY: str
    DESCRIPTION: str
    EXAMPLES: str

    def add_arguments(self, parser: argparse.ArgumentParser) -> None: ...

    def run(self, args: argparse.Namespace) -> int: ...


class Formatter(argparse.RawDescriptionHelpFormatter):
    def __init__(self, prog: str) -> None:
        super().__init__(prog, max_help_position=32, width=100)


def global_flags(parser: argparse.ArgumentParser, suppress: bool = False) -> None:
    """-C, -q, -v, --no-color. On subcommands they default to SUPPRESS so either position works."""
    default = argparse.SUPPRESS if suppress else None
    parser.add_argument("-C", "--dir", metavar="DIR", default=default if suppress else ".",
                        help="run as if started in DIR (default: current folder)")
    parser.add_argument("-q", "--quiet", action="store_true", default=default if suppress else False,
                        help="only print warnings and errors")
    parser.add_argument("-v", "--verbose", action="store_true", default=default if suppress else False,
                        help="print more detail")
    parser.add_argument("--no-color", action="store_true", default=default if suppress else False,
                        help="no coloured output (also: NO_COLOR=1)")


def root(args: argparse.Namespace) -> Path:
    return Path(getattr(args, "dir", ".") or ".").resolve()


def epilog(examples: str) -> str:
    lines = [line.rstrip() for line in examples.strip("\n").splitlines()]
    return "examples:\n" + "\n".join(f"  {line}" if line else "" for line in lines)
