"""The `rynz` command: global flags, one module per subcommand, friendly errors instead of tracebacks."""

from __future__ import annotations

import argparse
import sys
from types import ModuleType

from rynz import __version__, log
from rynz.cli import (
    add,
    build,
    check,
    clean,
    config,
    images,
    init_ci,
    migrate,
    new,
    ping,
    plugins,
    serve,
    stats,
    theme,
)
from rynz.cli._common import Formatter, epilog, global_flags
from rynz.errors import BuildError, RynzError

COMMANDS: list[ModuleType] = [new, add, build, serve, check, ping, config, migrate, init_ci, images, theme,
                              plugins, stats, clean]

DESCRIPTION = """\
rynz turns a folder of Markdown files into a plain, fast website:
class-free HTML, no JavaScript, no tracking. Feeds, sitemap, SEO tags, JSON-LD,
llms.txt, Gemini and more are built in and switched on in rynz.yml.
"""

EXAMPLES = """
rynz new my-site && cd my-site
rynz serve                 preview at http://127.0.0.1:5555
rynz build --check         build public/ and run the checks
rynz help build            help for one command
"""


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="rynz", description=DESCRIPTION, epilog=epilog(EXAMPLES),
                                  formatter_class=Formatter)
    top.add_argument("--version", action="version", version=f"rynz {__version__}")
    global_flags(top)
    subs = top.add_subparsers(dest="command", metavar="<command>", title="commands")
    for module in COMMANDS:
        sub = subs.add_parser(module.NAME, help=module.SUMMARY, description=module.DESCRIPTION,
                              epilog=epilog(module.EXAMPLES), formatter_class=Formatter)
        global_flags(sub, suppress=True)
        module.add_arguments(sub)
        sub.set_defaults(_run=module.run)
    help_cmd = subs.add_parser("help", help="show help for a command")
    help_cmd.add_argument("topic", nargs="?")
    return top


def main(argv: list[str] | None = None) -> int:
    top = parser()
    args = top.parse_args(argv)
    level = log.QUIET if args.quiet else log.VERBOSE if args.verbose else log.NORMAL
    log.configure(level, False if args.no_color else None)
    if args.command in (None, "help"):
        topic = getattr(args, "topic", None)
        if topic:
            top.parse_args([topic, "--help"])
        top.print_help()
        return 0
    try:
        return int(args._run(args) or 0)
    except BuildError as exc:
        for err in exc.errors:
            log.error(str(err))
        log.error(str(exc))
        return 1
    except RynzError as exc:
        log.error(str(exc))
        return 1
    except KeyboardInterrupt:
        log.info("")
        return 130


if __name__ == "__main__":
    sys.exit(main())
