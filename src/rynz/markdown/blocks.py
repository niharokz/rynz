"""Block post-processors: code highlighting, class/style stripping, heading anchors, callouts and figures."""

from __future__ import annotations

import html
import re

from rynz.markdown.highlight import highlight
from rynz.markdown.html_utils import outside_pre, parse_attrs, render_attrs

CODE_RE = re.compile(r'<pre><code(?: class="([\w+#.-]+)(?: language-[\w+#.-]+)?")?>(.*?)</code></pre>', re.S)
CLASS_STYLE_RE = re.compile(r'\s+(?:class|style)="[^"]*"')
HEADING_RE = re.compile(r'<h([2-4]) id="([^"]+)">(.*?)</h\1>', re.S)
CALLOUT_START = re.compile(r"<blockquote>\s*<p>\[!(\w+)\][ \t]*(?:<br\s*/?>)?\s*", re.I)
FIGURE_RE = re.compile(r'<p>\s*(<img\b[^>]*\btitle="([^"]*)"[^>]*?/?>)\s*</p>')
TOC_ITEM_RE = re.compile(r"<li>")
CALLOUT_TITLES = {"note": "Note", "tip": "Tip", "important": "Important", "warning": "Warning",
                  "caution": "Caution", "info": "Info", "danger": "Danger"}


def code_blocks(text: str, enabled: bool) -> str:
    def repl(match: re.Match[str]) -> str:
        lang = (match.group(1) or "").strip()
        code = html.unescape(match.group(2)).rstrip("\n")
        body = highlight(code, lang) if enabled and lang else html.escape(code, quote=False)
        data = f' data-lang="{html.escape(lang)}"' if lang else ""
        return f"<pre><code{data}>{body}</code></pre>"

    return CODE_RE.sub(repl, text)


def strip_class_style(text: str) -> str:
    """markdown2 adds class= to footnotes and task lists; remove class and style outside code."""
    return outside_pre(text, lambda part: CLASS_STYLE_RE.sub("", part))


def anchors(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        level, ident, inner = match.groups()
        return f'<h{level} id="{ident}">{inner} <a href="#{ident}" aria-label="Link to this section">#</a></h{level}>'

    return outside_pre(text, lambda part: HEADING_RE.sub(repl, part))


def callouts(text: str) -> str:
    """> [!NOTE] text  →  <aside><strong>Note</strong><p>text</p></aside> (nested blockquotes handled)."""
    out, pos = [], 0
    while True:
        match = CALLOUT_START.search(text, pos)
        if not match:
            out.append(text[pos:])
            return "".join(out)
        depth, i = 1, match.end()
        while depth and i < len(text):
            nxt_open = text.find("<blockquote>", i)
            nxt_close = text.find("</blockquote>", i)
            if nxt_close == -1:
                break
            if nxt_open != -1 and nxt_open < nxt_close:
                depth, i = depth + 1, nxt_open + len("<blockquote>")
            else:
                depth, i = depth - 1, nxt_close + len("</blockquote>")
        if depth:
            out.append(text[pos:])
            return "".join(out)
        kind = match.group(1).lower()
        title = CALLOUT_TITLES.get(kind, kind.title())
        inner = text[match.end():i - len("</blockquote>")].strip()
        inner = "<p>" + inner if not inner.startswith("<") or inner.startswith(("<a", "<em", "<strong", "<code")) \
            else inner
        inner = re.sub(r"^<p>\s*</p>\s*", "", inner)
        out.append(text[pos:match.start()])
        out.append(f"<aside>\n<strong>{title}</strong>\n{inner}\n</aside>")
        pos = i


def figures(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        tag, caption = match.group(1), match.group(2)
        attrs = parse_attrs(tag[4:].rstrip("/> "))
        attrs.pop("title", None)
        return f"<figure>\n<img{render_attrs(attrs)}>\n<figcaption>{caption}</figcaption>\n</figure>"

    return outside_pre(text, lambda part: FIGURE_RE.sub(repl, part))


FOOTNOTES_RE = re.compile(r'<div>\s*<hr />\s*(<ol>\s*<li id="fn-.*?</ol>)\s*</div>', re.S)


def footnotes(text: str) -> str:
    """markdown2 wraps footnotes in a bare <div>; make it a labelled section."""
    return FOOTNOTES_RE.sub(r'<section aria-label="Footnotes">\n<hr>\n\1\n</section>', text)


def count_headings(text: str) -> int:
    return len(re.findall(r"<h[2-4]\b", text))
