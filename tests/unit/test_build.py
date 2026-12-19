from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from rynz.build.pipeline import Builder
from rynz.build.writer import safe_output_dir
from rynz.config import load
from rynz.errors import BuildError, RynzError
from tests.conftest import write


def test_full_build_outputs(site: Path) -> None:
    result = Builder(site, today=dt.date(2026, 1, 1)).build()
    out = result.out
    for name in ("index.html", "hello.html", "about.html", "notes.html", "tags.html", "tags/a.html", "rss.xml",
                 "sitemap.xml", "robots.txt", "404.html"):
        assert (out / name).is_file(), name
    css = [p.name for p in out.glob("nss.*.css")]
    assert len(css) == 1
    assert f'href="/{css[0]}"' in (out / "hello.html").read_text()


def test_template_context_contract(site: Path) -> None:
    write(site / "templates" / "page.html", "{{ page.title }}|{{ site.title }}|{{ config.site.url }}|"
          "{{ content }}|{{ header }}|{{ footer }}|{{ menu | length }}|{{ footer_menu | length }}|"
          "{{ list is none }}|{{ feeds[0].url }}")
    write(site / "content" / "_partials" / "footer.md", "Foot")
    out = Builder(site).build().out
    text = (out / "about.html").read_text()
    assert text.startswith("About|test.site|https://test.site|<p>About page.</p>")
    assert "<p>Foot</p>" in text and text.endswith("|0|0|True|/rss.xml")


def test_frontmatter_template_override(site: Path) -> None:
    write(site / "templates" / "special.html", "special {{ page.slug }}")
    write(site / "content" / "note" / "s.md", "---\ntitle: S\ntemplate: special.html\n---\n")
    assert (Builder(site).build().out / "s.html").read_text() == "special s"


def test_failed_build_keeps_old_output(site: Path) -> None:
    out = Builder(site).build().out
    marker = out / "keep.txt"
    marker.write_text("x")
    write(site / "content" / "note" / "bad.md", "---\ntitle: Bad\ndata: missing.yml\n---\n")
    with pytest.raises(BuildError):
        Builder(site).build()
    assert marker.exists()  # nothing was swapped in


def test_incremental_removes_stale(site: Path) -> None:
    Builder(site, incremental=True).build()
    (site / "content" / "note" / "about.md").unlink()
    out = Builder(site, incremental=True).build().out
    assert not (out / "about.html").exists()


def test_drafts(site: Path) -> None:
    write(site / "content" / "note" / "wip.md", "---\ntitle: Work in progress\ndraft: true\n---\n")
    assert not (Builder(site).build().out / "wip.html").exists()
    html = (Builder(site, drafts=True).build().out / "wip.html").read_text()
    assert "<mark>draft</mark>" in html


def test_output_dir_safety(site: Path) -> None:
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "paths: {output: content}\n")
    with pytest.raises(RynzError, match="content"):
        safe_output_dir(load(site))
    write(site / "rynz.yml", (site / "rynz.yml").read_text().replace("output: content", "output: ."))
    with pytest.raises(RynzError, match="project itself"):
        safe_output_dir(load(site))


def test_git_dates(site: Path) -> None:
    import subprocess

    write(site / "rynz.yml", (site / "rynz.yml").read_text().replace("source: frontmatter", "source: git"))
    write(site / "content" / "note" / "g.md", "---\ntitle: G\ntype: post\n---\nx\n")
    env = {"GIT_AUTHOR_DATE": "2020-05-05T10:00:00", "GIT_COMMITTER_DATE": "2020-05-05T10:00:00",
           "HOME": str(site), "PATH": __import__("os").environ["PATH"]}
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "a"]):
        subprocess.run(["git", "-C", str(site), *cmd], check=True, env=env)
    result = Builder(site).build()
    page = result.site.page("g")
    assert page is not None and page.created == dt.date(2020, 5, 5) and page.updated == dt.date(2020, 5, 5)
