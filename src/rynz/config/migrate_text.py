"""Text-level helpers for `rynz migrate`: edit frontmatter line by line, and read gem.py's header without running it.

Frontmatter is edited in place (never re-dumped) so a migration diff shows only the lines that really change.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

import yaml

KEY_RE = re.compile(r"^([A-Za-z_][\w-]*)(\s*):(.*)$")


def _blocks(head: list[str]) -> list[tuple[str | None, list[str]]]:
    """Split frontmatter lines into (top-level key, its lines); continuation lines stay with their key."""
    blocks: list[tuple[str | None, list[str]]] = []
    for line in head:
        match = KEY_RE.match(line)
        if match:
            blocks.append((match.group(1), [line]))
        elif blocks:
            blocks[-1][1].append(line)
        else:
            blocks.append((None, [line]))
    return blocks


def _rename(lines: list[str], new_key: str) -> list[str]:
    match = KEY_RE.match(lines[0])
    assert match
    return [f"{new_key}{match.group(2)}:{match.group(3)}", *lines[1:]]


def _unquote(item: str) -> str:
    item = item.strip()
    return item[1:-1] if len(item) >= 2 and item[0] == item[-1] and item[0] in "\"'" else item


def _drop_tag(lines: list[str], tag: str) -> list[str]:
    """Remove one tag, keeping the list's own style: [a, b], "a, b" or a block list."""
    match = KEY_RE.match(lines[0])
    assert match
    key, space, value = match.group(1), match.group(2), match.group(3)
    flow = re.match(r"^(\s*)\[(.*)\](\s*(#.*)?)$", value)
    if flow:
        items = [i for i in flow.group(2).split(",") if i.strip()]
        kept = [i.strip() for i in items if _unquote(i) != tag]
        return [f"{key}{space}:{flow.group(1)}[{', '.join(kept)}]{flow.group(3)}", *lines[1:]]
    if value.strip() and not value.strip().startswith(("|", ">")):
        lead = value[: len(value) - len(value.lstrip())]
        raw = value.strip()
        quote = raw[0] if raw[:1] in "\"'" and raw[-1:] == raw[:1] else ""
        inner = raw[1:-1] if quote else raw
        kept = [i.strip() for i in inner.split(",") if i.strip() and _unquote(i) != tag]
        return [f"{key}{space}:{lead}{quote}{', '.join(kept)}{quote}", *lines[1:]]
    rest = [line for line in lines[1:] if not (line.strip().startswith("-") and _unquote(line.strip()[1:]) == tag)]
    return [lines[0], *rest]


def edit_frontmatter(text: str, posts_tag: str | None) -> tuple[str, list[str]]:
    """2.0 → 2.1 frontmatter edits on the raw text. Returns (new text, list of changes); unchanged text if none."""
    lines = text.splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.strip()), None)
    if start is None or lines[start].rstrip() != "---":
        return text, []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        return text, []
    newline = "\r\n" if lines[start].endswith("\r\n") else "\n"
    head = [line.rstrip("\r\n") for line in lines[start + 1:end]]
    try:
        meta: dict[str, Any] = yaml.safe_load("\n".join(head)) or {}
    except yaml.YAMLError:
        return text, []
    if not isinstance(meta, dict):
        return text, []
    blocks = _blocks(head)
    changes: list[str] = []
    out: list[tuple[str | None, list[str]]] = []
    for key, block in blocks:
        if key == "subtitle":
            if meta.get("description"):
                changes.append("subtitle removed (description already set)")
                continue
            block, key = _rename(block, "description"), "description"
            changes.append("subtitle → description")
        elif key == "date" and "updated" not in meta:
            block, key = _rename(block, "updated"), "updated"
            changes.append("date → updated")
        elif key == "showInHome":
            changes.append("showInHome removed")
            continue
        elif key == "tags" and posts_tag:
            raw = meta.get("tags")
            tag_list = [t.strip() for t in raw.split(",")] if isinstance(raw, str) else [str(t) for t in raw or []]
            if posts_tag in tag_list:
                block = _drop_tag(block, posts_tag)
                changes.append(f"tag {posts_tag} removed")
        out.append((key, block))
    raw_tags = meta.get("tags")
    tag_list = [t.strip() for t in raw_tags.split(",")] if isinstance(raw_tags, str) else \
        [str(t) for t in raw_tags or []]
    is_post = posts_tag is None or posts_tag in tag_list
    if is_post and meta.get("type") != "post":
        existing = next((i for i, (k, _) in enumerate(out) if k == "type"), None)
        if existing is not None:
            out[existing] = ("type", ["type: post"])
        else:
            anchor = next((i for i, (k, _) in enumerate(out) if k == "description"), None)
            if anchor is None:
                anchor = next((i for i, (k, _) in enumerate(out) if k == "title"), -1)
            out.insert(anchor + 1, ("type", ["type: post"]))
        changes.append("type: post")
    if not changes:
        return text, []
    new_head = [line for _, block in out for line in block]
    rebuilt = lines[: start + 1] + [line + newline for line in new_head] + lines[end:]
    return "".join(rebuilt), changes


# gem.py ---------------------------------------------------------------------

def _strings(node: ast.AST) -> str | None:
    """The text of a string constant or a + chain of them; None if anything else is mixed in."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _strings(node.left), _strings(node.right)
        return left + right if left is not None and right is not None else None
    return None


def _assignments(body: list[ast.stmt], name: str) -> list[tuple[int, str]]:
    """(line, text) of `name = "…"` and `name += "…"` outside loops and functions."""
    found: list[tuple[int, str]] = []
    for stmt in body:
        if isinstance(stmt, (ast.For, ast.While, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        targets: list[ast.expr] = []
        value: ast.expr | None = None
        if isinstance(stmt, ast.Assign):
            targets, value = stmt.targets, stmt.value
        elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.op, ast.Add):
            targets, value = [stmt.target], stmt.value
        if value is not None and any(isinstance(t, ast.Name) and t.id == name for t in targets):
            text = _strings(value)
            if text is not None:
                found.append((stmt.lineno, text))
        for field in ("body", "orelse", "finalbody"):
            inner = getattr(stmt, field, None)
            if isinstance(inner, list) and not isinstance(stmt, (ast.For, ast.While)):
                found.extend(_assignments(inner, name))
        for handler in getattr(stmt, "handlers", []) or []:
            found.extend(_assignments(handler.body, name))
    return found


def gemini_header(gem_py: Path, site_url: str = "") -> str | None:
    """The index header gem.py wrote: title, intro and its link lines, minus the log and the feed link.

    gem.py is parsed as text and never imported or run. Returns None if nothing usable is found.
    """
    try:
        tree = ast.parse(gem_py.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    pieces = sorted(_assignments(tree.body, "logFile"))
    if not pieces:
        return None
    text = "".join(piece for _, piece in pieces)
    lines = [line.rstrip() for line in text.splitlines()]
    kept: list[str] = []
    for line in lines:
        if re.match(r"^#{1,3}\s*log\s*$", line, re.I):
            continue
        if line.startswith("=>") and (line.split()[1].endswith((".xml", "/feed", ".rss")) if len(line.split()) > 1
                                      else False):
            continue
        kept.append(line)
    header = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()
    if not header.startswith("#"):
        return None
    return header + "\n"
