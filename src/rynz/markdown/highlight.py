"""Class-free syntax highlighting: tokens become plain elements that read fine even without CSS.

    keyword → <b>   comment → <i>   string → <samp>   number/constant → <var>
    function/class → <strong>   builtin → <em>   diff +/- → <ins>/<del>   error → <mark>
"""

from __future__ import annotations

import html

from rynz.markdown.languages import LANGS, Lang

ELEMENT = {"keyword": "b", "comment": "i", "string": "samp", "number": "var", "function": "strong",
           "builtin": "em"}


def _wrap(kind: str, text: str) -> str:
    tag = ELEMENT.get(kind)
    escaped = html.escape(text, quote=False)
    return f"<{tag}>{escaped}</{tag}>" if tag and text else escaped


def tokens(code: str, lang: Lang) -> list[tuple[str, str]]:
    """Split code into (kind, text) pairs."""
    out: list[tuple[str, str]] = []
    pos = 0
    last_word = ""
    for match in lang.pattern.finditer(code):
        if match.start() > pos:
            out.append(("plain", code[pos:match.start()]))
        group = match.lastgroup or "plain"
        text = match.group()
        if group == "word":
            word = text.lower() if lang.ignore_case else text
            if word in lang.keywords:
                kind = "keyword"
            elif word in lang.constants:
                kind = "number"
            elif last_word in lang.definers:
                kind = "function"
            elif word in lang.builtins:
                kind = "builtin"
            elif code[match.end():match.end() + 1] == "(":
                kind = "function"
            else:
                kind = "plain"
            last_word = word
        else:
            kind = group.rsplit("_", 1)[0]
            if not text.isspace():
                last_word = ""
        out.append((kind, text))
        pos = match.end()
    if pos < len(code):
        out.append(("plain", code[pos:]))
    return out


def diff(code: str) -> str:
    lines = []
    for line in code.split("\n"):
        escaped = html.escape(line, quote=False)
        if line.startswith(("+++", "---")) or line.startswith("@@"):
            lines.append(f"<b>{escaped}</b>")
        elif line.startswith("+"):
            lines.append(f"<ins>{escaped}</ins>")
        elif line.startswith("-"):
            lines.append(f"<del>{escaped}</del>")
        else:
            lines.append(escaped)
    return "\n".join(lines)


def highlight(code: str, language: str) -> str:
    """Highlighted HTML for the inside of <code>; unknown languages are just escaped."""
    name = language.lower()
    if name in ("diff", "patch"):
        return diff(code)
    lang = LANGS.get(name)
    if lang is None:
        return html.escape(code, quote=False)
    merged: list[tuple[str, str]] = []
    for kind, text in tokens(code, lang):
        if merged and merged[-1][0] == kind and kind == "plain":
            merged[-1] = (kind, merged[-1][1] + text)
        else:
            merged.append((kind, text))
    return "".join(_wrap(kind, text) if kind != "plain" else html.escape(text, quote=False) for kind, text in merged)


def supported() -> list[str]:
    return [*sorted(LANGS), "diff", "patch"]
