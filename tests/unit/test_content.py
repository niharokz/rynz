from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from rynz.config import load
from rynz.content import collections, loader
from rynz.content.frontmatter import dump, split
from rynz.content.page import Page, slugify
from rynz.content.urls import assign, output_for
from rynz.errors import ContentError
from tests.conftest import write


def test_split_and_dump_roundtrip(tmp_path: Path) -> None:
    meta, body = split("---\ntitle: 'A: b'\ntags: [x]\n---\nBody\n", tmp_path / "x.md")
    assert meta == {"title": "A: b", "tags": ["x"]}
    assert body == "Body\n"
    again, body2 = split(dump(meta, body), tmp_path / "x.md")
    assert again == meta and body2.strip() == "Body"


def test_unclosed_frontmatter(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="never closes"):
        split("---\ntitle: x\n", tmp_path / "x.md")


def test_discover_types_and_drafts(site: Path) -> None:
    write(site / "content" / "note" / "wip.md", "---\ntitle: W\ndraft: true\n---\nx\n")
    write(site / "content" / "_partials" / "header.md", "skip me")
    cfg = load(site)
    pages, drafts = loader.discover(cfg)
    by_slug = {p.slug: p for p in pages}
    assert set(by_slug) == {"hello", "about"}
    assert by_slug["hello"].is_post and by_slug["about"].type == "page"
    assert by_slug["hello"].created == dt.date(2025, 1, 2)
    assert by_slug["hello"].folder == "note"
    assert [d.slug for d in drafts] == ["wip"]


def test_bad_type(site: Path) -> None:
    write(site / "content" / "note" / "x.md", "---\ntitle: X\ntype: blog\n---\n")
    with pytest.raises(ContentError, match="post or page"):
        loader.discover(load(site))


@pytest.mark.parametrize(("style", "expected"), [
    ("clean", ("vim.html", "/vim")), ("pretty", ("vim/index.html", "/vim/")), ("flat", ("vim.html", "/vim.html")),
])
def test_output_for(style: str, expected: tuple[str, str]) -> None:
    assert output_for("vim", style) == expected
    assert output_for("404", style) == ("404.html", "/404")
    assert output_for("", style) == ("index.html", "/")


def test_assign_reports_clashes(site: Path) -> None:
    cfg = load(site)
    a = Page(source=site / "a.md", slug="same", title="A")
    b = Page(source=site / "b.md", slug="same", title="B")
    errors = assign([a, b], cfg)
    assert errors and "also written" in str(errors[0])
    assert a.permalink == "https://test.site/same"


def _post(slug: str, created: str, tags: list[str], pinned: bool = False) -> Page:
    return Page(source=None, slug=slug, title=slug, type="post", created=dt.date.fromisoformat(created), tags=tags,
                pinned=pinned)


def test_collections() -> None:
    posts = collections.sort_posts([_post("a", "2024-01-01", ["x"]), _post("b", "2025-01-01", ["x", "y"]),
                                    _post("c", "2023-01-01", ["y"], pinned=True)], "created")
    assert [p.slug for p in posts] == ["b", "a", "c"]
    collections.link_neighbours(posts)
    assert posts[0].prev is posts[1] and posts[1].next is posts[0]
    collections.link_related(posts, 3, set())
    assert posts[1].related == [posts[0]]
    assert [p.slug for p in collections.home_posts(posts, 2, True)] == ["c", "b"]
    assert [y for y, _ in collections.by_year(posts)] == [2025, 2024, 2023]
    assert list(collections.tag_index(posts, {"y"})) == ["x"]


def test_summary_and_slugify() -> None:
    assert loader.plain_summary("# Head\n\nFirst *real* [para](x).\n\nSecond") == "First real para."
    assert slugify("Héllo, World!") == "hello-world"
