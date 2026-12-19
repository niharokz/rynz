"""Tests for the 2.1.1 fixes (numbers match the 2.1.1 changelog)."""

from __future__ import annotations

import datetime as dt
import textwrap
from pathlib import Path

from rynz.build.pipeline import Builder
from rynz.check.engine import run_checks
from rynz.cli import main
from rynz.config import load
from rynz.config.migrate_text import edit_frontmatter, gemini_header
from tests.conftest import write

GEM_PY = '''
from yaml import safe_load
try:
    def create_log(post_detail, md, note):
        logfile = "#" + post_detail.get("title") + "\\n"
        return logfile
    logs = []
    logFile="# nihar's page on gemini\\n\\nNamaste! I'm Nihar, a hobbyist systems programmer from India.\\n\\n## Log\\n"
    for log in logs:
        logFile += "=> /log/"+log.get("url")+" "
    logFile+="\\n## Places to get me: \\n=> https://nih.ar Website\\n=> mailto:hi@nihars.com Email nihar (hi@nihars.com)\\n"
    logFile+="=> https://codeberg.org/niharokz My Git\\n=> https://fosstodon.org/@nihar Mastodon\\n=> https://nih.ar/rss.xml RSS articles"
    logFile+="\\n=> https://nih.ar/public-key.txt pgpkey"
except:
    print("Gem creation failed")
'''


def build(site: Path, **kw: object):  # type: ignore[no-untyped-def]
    return Builder(site, today=dt.date(2026, 1, 1), **kw).build()  # type: ignore[arg-type]


def add_config(site: Path, text: str) -> None:
    (site / "rynz.yml").write_text((site / "rynz.yml").read_text() + textwrap.dedent(text))


# 1, 2: config is a template global
def test_robots_sitemap_and_extra(site: Path) -> None:
    add_config(site, "robots: {extra: 'Disallow: /private/'}\n")
    text = (build(site).out / "robots.txt").read_text()
    assert "Sitemap: https://test.site/sitemap.xml" in text and "Disallow: /private/" in text


def test_gemini_rss_line(site: Path) -> None:
    add_config(site, "gemini: true\n")
    assert "=> https://test.site/rss.xml RSS feed" in (build(site).out / "gem" / "index.gmi").read_text()


def test_config_global_in_site_template(site: Path) -> None:
    write(site / "templates" / "page.html", "{{ config.site.url }}")
    assert (build(site).out / "about.html").read_text() == "https://test.site"


# 3: years follow content.sort
def test_years_follow_sort_updated(site: Path) -> None:
    add_config(site, "content: {sort: updated}\n")
    write(site / "content" / "note" / "old.md",
          "---\ntitle: Old\ntype: post\ncreated: 2026-01-01\nupdated: 2024-03-03\n---\nx\n")
    html = (build(site).out / "notes.html").read_text()
    assert html.index("<h2>2024</h2>") < html.index("/old") < html.find("<h2>2023</h2>") or "<h2>2026</h2>" not in html
    section_2024 = html.split("<h2>2024</h2>")[1].split("<h2>")[0]
    assert "/old" in section_2024


# 4: content.toc default
def test_content_toc_false(site: Path) -> None:
    add_config(site, "content: {toc: false}\n")
    body = "\n\n".join(f"## H{i}" for i in range(5))
    write(site / "content" / "note" / "long.md", f"---\ntitle: Long\n---\n{body}\n")
    write(site / "content" / "note" / "wanted.md", f"---\ntitle: Wanted\ntoc: true\n---\n{body}\n")
    out = build(site).out
    assert "On this page" not in (out / "long.html").read_text()
    assert "On this page" in (out / "wanted.html").read_text()


# 5, 6, 7: migrate
def test_frontmatter_edit_is_minimal() -> None:
    text = ('---\ntitle: "What I\'m Doing Now"\nsubtitle: "The sub: here"\ntags: [home, linux]\n'
            'date: 2026-12-19\ntoc: true\n---\nBody\n')
    new, changes = edit_frontmatter(text, "home")
    assert new == ('---\ntitle: "What I\'m Doing Now"\ndescription: "The sub: here"\ntype: post\ntags: [linux]\n'
                   'updated: 2026-12-19\ntoc: true\n---\nBody\n')
    assert set(changes) == {"subtitle → description", "date → updated", "tag home removed", "type: post"}


def test_frontmatter_block_tags_and_pages() -> None:
    new, _ = edit_frontmatter("---\ntitle: T\ntags:\n  - home\n  - x\n---\n", "home")
    assert new == "---\ntitle: T\ntype: post\ntags:\n  - x\n---\n"
    page, changes = edit_frontmatter("---\ntitle: P\nsubtitle: S\ntags: [x]\n---\n", "home")
    assert page == "---\ntitle: P\ndescription: S\ntags: [x]\n---\n" and "type: post" not in changes


def test_gemini_header_from_gem_py(tmp_path: Path) -> None:
    gem = write(tmp_path / "gem.py", GEM_PY)
    header = gemini_header(gem) or ""
    assert header.startswith("# nihar's page on gemini\n\nNamaste! I'm Nihar")
    for line in ("=> https://nih.ar Website", "Email nihar", "My Git", "Mastodon", "pgpkey"):
        assert line in header
    assert "## Log" not in header and "rss.xml" not in header


def test_migrate_writes_toc_and_date_format(tmp_path: Path) -> None:
    write(tmp_path / "config.yml", "title: t\nurl: https://t.t\nposts: {tag: home}\n")
    write(tmp_path / "gem.py", GEM_PY)
    write(tmp_path / "content" / "note" / "a.md", "---\ntitle: A\ntags: [home]\ndate: 2024-01-01\n---\nx\n")
    assert main(["-C", str(tmp_path), "migrate", "--force"]) == 0
    cfg = load(tmp_path)
    assert cfg.content.toc is False and cfg.dates.format == "%Y-%m-%d"
    assert "Namaste!" in (tmp_path / "content" / "_partials" / "gemini-header.gmi").read_text()


# 8: meta line
def test_meta_line_is_one_line_with_label(site: Path) -> None:
    cfg = site / "rynz.yml"
    cfg.write_text(cfg.read_text().replace("source: frontmatter", "source: frontmatter\n  updated_label: Last updated"))
    html = (build(site).out / "hello.html").read_text()
    line = next(x for x in html.splitlines() if x.startswith("<p><small>"))
    assert line == ('<p><small>Last updated <time datetime="2025-01-02">02 Jan 2025</time> · 1 min read · '
                    '<a href="/tags/a">#a</a> · <a href="/tags/b">#b</a></small></p>')


# 9: no anchors in partials or on the home page
def test_anchors_not_in_partials_or_home(site: Path) -> None:
    write(site / "content" / "_index.md", "## Projects\n\nx\n")
    write(site / "content" / "_partials" / "footer.md", "## Footer heading\n")
    out = build(site).out
    home = (out / "index.html").read_text()
    assert 'id="projects"' in home and 'href="#projects"' not in home
    assert 'href="#footer-heading"' not in (out / "about.html").read_text()
    add_config(site, "markdown: {anchors_on_home: true}\n")
    assert 'href="#projects"' in (build(site).out / "index.html").read_text()


# 10: fingerprint options
def test_fingerprint_keep_original_and_exclude(site: Path) -> None:
    write(site / "static" / "extra.css", "p{color:red}")
    add_config(site, "build: {fingerprint_keep_original: true, fingerprint_exclude: [extra.css]}\n")
    out = build(site).out
    hashed = next(out.glob("nss.*.css"))
    assert (out / "nss.css").read_bytes() == hashed.read_bytes()
    assert f'href="/{hashed.name}"' in (out / "hello.html").read_text()
    assert (out / "extra.css").is_file() and not list(out.glob("extra.*.css"))


# 11: list_ai
def test_robots_list_ai(site: Path) -> None:
    add_config(site, "robots: {list_ai: true}\n")
    text = (build(site).out / "robots.txt").read_text()
    assert "# AI crawlers: allowed" in text and "User-agent: GPTBot" in text and "Disallow" not in text
    assert text.index("GPTBot") < text.index("User-agent: *")


# 12: home title length
def test_home_title_not_flagged(site: Path) -> None:
    out = build(site).out
    report = run_checks(load(site), out, only=["meta.title-length"])
    assert all(i.file != "index.html" for i in report.issues)


# 13: CI ping job uses the artifact
def test_gitlab_ci_ping_without_rebuild(site: Path) -> None:
    add_config(site, "indexnow: {enabled: true, key: abcdef0123456789}\n")
    assert main(["-C", str(site), "init-ci", "gitlab"]) == 0
    ci = (site / ".gitlab-ci.yml").read_text()
    job = ci.split("indexnow:")[1]
    assert "artifacts: true" in job and "rynz build" not in job and "rynz ping --wait 90" in job


# 14: overlap notes once with --check
def test_overlap_printed_once(site: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    write(site / "static" / "humans.txt", "old")
    add_config(site, "humans_txt: true\n")
    main(["-C", str(site), "build", "--check"])
    out = capsys.readouterr()
    lines = [x for x in (out.out + out.err).splitlines() if "humans.txt" in x]
    assert len(lines) == 1
