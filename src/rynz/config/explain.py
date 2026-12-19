"""Human text about config keys: `rynz config --explain KEY` and the generated docs reference."""

from __future__ import annotations

import json
from typing import Any

from rynz.config.schema import Key, lookup, walk


def _show(value: Any) -> str:
    if isinstance(value, str):
        return f'"{value}"' if value else '""'
    return json.dumps(value)


def explain(dotted: str) -> str:
    node = lookup(dotted)
    if node is None:
        raise KeyError(dotted)
    if isinstance(node, Key):
        lines = [dotted, f"  {node.help}", f"  default: {_show(node.default)}"]
        if node.choices:
            lines.append("  allowed: " + ", ".join(str(c) for c in node.choices))
        if node.required:
            lines.append("  required")
        return "\n".join(lines)
    keys = [k for k, _ in walk(node, dotted + ".")]
    return f"{dotted} is a section with: " + ", ".join(keys)


def reference_markdown() -> str:
    """The full config reference as Markdown, grouped by top-level section."""
    out: list[str] = []
    section = None
    for dotted, key in walk():
        top = dotted.split(".")[0]
        if top != section:
            section = top
            out += ["", f"## {top}", "", "| Key | Default | What it does |", "|---|---|---|"]
        note = key.help + (f" Allowed: {', '.join(map(str, key.choices))}." if key.choices else "")
        note += " **Required.**" if key.required else ""
        note = note.replace("|", "/").replace("<", "&lt;").replace(">", "&gt;")
        out.append(f"| `{dotted}` | `{_show(key.default)}` | {note} |")
    return "\n".join(out).strip() + "\n"
