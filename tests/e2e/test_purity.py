"""No class=, no style= and no executable <script> in anything rynz generates."""

from __future__ import annotations

import re
from pathlib import Path

from rynz.build.pipeline import Builder
from rynz.cli import main

SCRIPT = re.compile(r"<script\b(?![^>]*type=\"application/ld\+json\")", re.I)


def assert_pure(out: Path) -> None:
    pages = list(out.rglob("*.html"))
    assert pages
    for page in pages:
        html = page.read_text(encoding="utf-8")
        outside_code = re.sub(r"<pre>.*?</pre>", "", html, flags=re.S)
        assert "class=" not in outside_code, page
        assert "style=" not in outside_code, page
        assert not SCRIPT.search(html), page
        assert not re.search(r"\son\w+=", outside_code), page


def test_example_blog_is_pure(example: Path) -> None:
    assert_pure(Builder(example, drafts=True).build().out)


def test_new_site_is_pure(tmp_path: Path) -> None:
    main(["-C", str(tmp_path), "new", "fresh"])
    assert_pure(Builder(tmp_path / "fresh").build().out)


def test_default_page_weight(tmp_path: Path) -> None:
    main(["-C", str(tmp_path), "new", "fresh"])
    out = Builder(tmp_path / "fresh").build().out
    css = next(out.glob("nss.*.css")).stat().st_size
    page = (out / "about.html").stat().st_size
    assert css + page < 100 * 1024
