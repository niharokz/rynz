"""Generate docs/content/note/config-reference.md and cli-reference.md from the schema and argparse.

Run before building the docs: python scripts/gen_docs.py
"""

from __future__ import annotations

import argparse
import contextlib
import io
from pathlib import Path

from rynz.cli import COMMANDS, parser
from rynz.config.explain import reference_markdown

NOTES = Path(__file__).resolve().parent.parent / "docs" / "content" / "note"

CONFIG_HEAD = """---
title: "rynz.yml reference: every setting and its default"
description: Every key rynz.yml accepts, with its default value and what it does, generated from the same schema rynz uses to validate your config.
toc: true
---

Generated from rynz's config schema. Only `site.title` and `site.url` are required. Run
`rynz config` to see your merged settings and `rynz config --explain KEY` for one key.

"""

CLI_HEAD = """---
title: Command-line reference for every rynz command
description: Every rynz command with its options and examples, generated from the same argparse definitions the rynz CLI uses, so it is always current.
toc: true
---

Every command accepts `-C DIR`, `-q`, `-v` and `--no-color`. `rynz help <command>` prints the same text.

"""


def cli_markdown() -> str:
    top = parser()
    subs = next(a for a in top._actions if isinstance(a, argparse._SubParsersAction))
    out = []
    for module in COMMANDS:
        sub = subs.choices[module.NAME]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sub.print_help()
        out += [f"## rynz {module.NAME}", "", module.SUMMARY[0].upper() + module.SUMMARY[1:] + ".", "",
                "```", buf.getvalue().replace("usage: rynz", "rynz").rstrip(), "```", ""]
    return "\n".join(out)


def main() -> None:
    NOTES.mkdir(parents=True, exist_ok=True)
    (NOTES / "config-reference.md").write_text(CONFIG_HEAD + reference_markdown(), encoding="utf-8")
    (NOTES / "cli-reference.md").write_text(CLI_HEAD + cli_markdown(), encoding="utf-8")
    print("wrote config-reference.md and cli-reference.md")


if __name__ == "__main__":
    main()
