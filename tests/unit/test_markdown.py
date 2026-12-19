from __future__ import annotations

import struct
from pathlib import Path

from rynz.config.loader import Config
from rynz.config.schema import defaults
from rynz.markdown import Renderer, highlight
from rynz.markdown.images import image_size


def renderer(tmp_path: Path | None = None) -> Renderer:
    data = defaults()
    data["site"]["url"] = "https://ex.com"
    return Renderer(Config(data), [tmp_path] if tmp_path else [], lambda p: "/" + p.rsplit(".", 1)[0].lstrip("/"))


def test_no_class_or_style_anywhere() -> None:
    text = "- [ ] task\n\nNote[^1]\n\n[^1]: foot\n\n```python\nx = '<p class=\"y\">'\n```\n"
    html = renderer().render(text).html
    outside_code = html.split("<pre>")[0]
    assert "class=" not in outside_code and "style=" not in html
    assert 'class="y"' in html  # code samples are left alone (escaped quotes inside <samp>)


def test_highlight_elements() -> None:
    out = highlight("def f(): return 1  # c", "python")
    assert "<b>def</b>" in out and "<strong>f</strong>" in out and "<var>1</var>" in out and "<i># c</i>" in out
    assert highlight("<a>", "nope") == "&lt;a&gt;"
    diff = highlight("+add\n-del\n same", "diff")
    assert "<ins>+add</ins>" in diff and "<del>-del</del>" in diff


def test_code_block_has_data_lang() -> None:
    html = renderer().render("```yaml\na: 1\n```\n").html
    assert '<pre><code data-lang="yaml"><b>a</b>: <var>1</var></code></pre>' in html


def test_anchors_callouts_figures_links(tmp_path: Path) -> None:
    md = ("## Title\n\n> [!WARNING]\n> careful\n\n![alt](/pic.png \"Caption\")\n\n"
          "[a](other.md#x) [b](https://ex.com/page) [c](https://elsewhere.org)\n")
    html = renderer(tmp_path).render(md).html
    assert '<a href="#title" aria-label="Link to this section">#</a></h2>' in html
    assert "<aside>\n<strong>Warning</strong>" in html and "<blockquote>" not in html
    assert "<figcaption>Caption</figcaption>" in html and "title=" not in html
    assert 'href="/other#x"' in html and 'href="/page"' in html
    assert 'href="https://elsewhere.org" rel="noopener"' in html


def test_image_sizes_and_lazy(tmp_path: Path) -> None:
    png = tmp_path / "pic.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", 40, 30) + b"\0" * 8)
    assert image_size(png) == (40, 30)
    html = renderer(tmp_path).render("![a](/pic.png)\n\n![b](/pic.png)\n").html
    first, second = html.split("<img")[1:3]
    assert 'width="40" height="30"' in first and "loading" not in first
    assert 'loading="lazy"' in second


def test_toc_and_heading_count() -> None:
    result = renderer().render("## a\n## b\n### c\n## d\n")
    assert result.headings == 4 and 'href="#c"' in result.toc
