from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from rynz.build.pipeline import Builder
from rynz.features.gemini import to_gemtext
from rynz.features.robots import agents
from rynz.plugins.api import PluginAPI
from rynz.render.filters import absolutize, ago, rfc822
from tests.conftest import write


def build(site: Path, **kw: object):  # type: ignore[no-untyped-def]
    return Builder(site, today=dt.date(2026, 1, 1), **kw).build()  # type: ignore[arg-type]


def test_robots_modes(site: Path) -> None:
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "robots: {ai: search-only}\n")
    text = (build(site).out / "robots.txt").read_text()
    lists = agents()
    assert all(f"User-agent: {a}" in text for a in lists["training"])
    blocked, _, allowed = text.partition("Disallow: /")
    assert "GPTBot" in blocked and "OAI-SearchBot" in allowed


def test_feeds_and_sitemap(site: Path) -> None:
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "feeds: {atom: true, json: true}\n")
    out = build(site).out
    rss = (out / "rss.xml").read_text()
    assert "<content:encoded><![CDATA[<p>Hello <strong>world</strong>.</p>" in rss
    assert "<category>a</category>" in rss and 'href="/feed.xsl"' in rss
    assert "<entry>" in (out / "atom.xml").read_text()
    assert '"version": "https://jsonfeed.org/version/1.1"' in (out / "feed.json").read_text()
    sitemap = (out / "sitemap.xml").read_text()
    assert "<loc>https://test.site/hello</loc>" in sitemap and "<loc>https://test.site/notes</loc>" in sitemap


def test_llms_gemini_security_humans(site: Path) -> None:
    extra = ("llms: {enabled: true, about: [about]}\ngemini: true\nhumans_txt: true\n"
             "security_txt: {enabled: true, contact: 'mailto:a@b.c'}\n")
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + extra)
    out = build(site).out
    llms = (out / "llms.txt").read_text()
    assert "## About" in llms and "[Hello there](https://test.site/hello)" in llms
    assert "# Hello there" in (out / "llms-full.txt").read_text()
    assert "=> /log/hello.gmi 2025-01-02 - Hello there" in (out / "gem" / "index.gmi").read_text()
    assert (out / "gem" / "log" / "hello.gmi").is_file()
    assert not (out / "gem" / "log" / "about.gmi").exists()  # posts only
    sec = (out / ".well-known" / "security.txt").read_text()
    assert "Expires: 2027-01-01T00:00:00Z" in sec
    assert "Site: https://test.site" in (out / "humans.txt").read_text()


def test_hosting_files(site: Path) -> None:
    write(site / "content" / "note" / "moved.md", "---\ntitle: Moved\naliases: [old/path]\n---\nx\n")
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "hosting: {target: cloudflare-pages}\n")
    out = build(site).out
    assert "/old/path /moved 301" in (out / "_redirects").read_text()
    headers = (out / "_headers").read_text()
    assert "immutable" in headers and "script-src 'none'" in headers
    assert not (out / "old" / "path.html").exists()


def test_redirect_pages_without_host(site: Path) -> None:
    write(site / "content" / "note" / "moved.md", "---\ntitle: Moved\naliases: [old/path]\n---\nx\n")
    out = build(site).out
    page = (out / "old" / "path.html").read_text()
    assert 'http-equiv="refresh"' in page and "<script" not in page


def test_gitlab_pages_has_no_headers(site: Path) -> None:
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "hosting: {target: gitlab-pages}\n")
    assert not (build(site).out / "_headers").exists()


def test_generated_file_wins_over_static(site: Path) -> None:
    write(site / "static" / "humans.txt", "old static copy")
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "humans_txt: true\n")
    result = build(site)
    assert "old static copy" not in (result.out / "humans.txt").read_text()
    assert result.overlaps == ["humans.txt"]


def test_gemtext() -> None:
    text = to_gemtext("# T\n\nSee [docs](/docs) and **bold**.\n\n- item\n\n```\ncode\n```\n", "https://x.y")
    assert "# T" in text and "See docs and bold." in text and "=> https://x.y/docs docs" in text
    assert "* item" in text and "```\ncode\n```" in text


def test_filters() -> None:
    assert ago(dt.date(2025, 12, 1), dt.date(2026, 1, 1)) == "1 month ago"
    assert ago(dt.date(2026, 1, 1), dt.date(2026, 1, 1)) == "today"
    assert rfc822(dt.date(2025, 1, 2)) == "Thu, 02 Jan 2025 00:00:00 +0000"
    html = absolutize('<a href="/x">x</a> <img src="/i.png" srcset="/a.webp 1w, /b.webp 2w">'
                      ' <h2>H <a href="#h" aria-label="Link to this section">#</a></h2>', "https://s.t")
    assert 'href="https://s.t/x"' in html and "https://s.t/b.webp 2w" in html and "aria-label" not in html


def test_plugin_api_rejects_unknown_and_old_hooks() -> None:
    api = PluginAPI()
    from rynz.errors import ConfigError

    with pytest.raises(ConfigError, match="renamed to `markdown_rendered`"):
        api.hook("html")
    calls: list[str] = []
    api.hook("page_rendered")(lambda page, html: html + "!")
    api.hook("after_write")(lambda site, paths: calls.append("done"))
    assert api.pipe("page_rendered", "x", None) == "x!"
    api.emit("after_write", None, [])
    assert calls == ["done"]


def test_site_plugin_from_path(site: Path) -> None:
    write(site / "my_plugin.py", '''
        from rynz.plugins import OutputFile

        def register(api):
            @api.generator
            def hello(site, ctx):
                yield OutputFile("hello.txt", "hi " + site.title)

            @api.hook("page_rendered")
            def stamp(page, html):
                return html.replace("</body>", "<!-- stamped --></body>")
    ''')
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "plugins: [my_plugin.py]\n")
    out = build(site).out
    assert (out / "hello.txt").read_text() == "hi test.site"
    assert "<!-- stamped -->" in (out / "hello.html").read_text()
