from __future__ import annotations

from pathlib import Path

from rynz.build.pipeline import Builder
from rynz.check.engine import run_checks
from rynz.config import load
from tests.conftest import write


def issues(site: Path, **kw: object) -> dict[str, list[str]]:
    Builder(site).build()
    cfg = load(site)
    report = run_checks(cfg, cfg.folder("output"), **kw)  # type: ignore[arg-type]
    out: dict[str, list[str]] = {}
    for issue in report.issues:
        out.setdefault(issue.rule, []).append(f"{issue.file}: {issue.message}")
    return out


def test_broken_links_and_anchors(site: Path) -> None:
    write(site / "content" / "note" / "links.md",
          "---\ntitle: Links\n---\n[x](/nowhere) [y](/hello#nope) [z](/hello) [w](https://ok.org)\n")
    found = issues(site)
    assert any("/nowhere" in m for m in found["links.internal"])
    assert any("#nope" in m for m in found["links.anchor"])
    assert all("/hello)" not in m for m in found["links.internal"])


def test_forbidden_markup(site: Path) -> None:
    write(site / "content" / "note" / "bad.md",
          '---\ntitle: Bad\n---\n<p class="x" style="y">hi</p>\n\n<script>alert(1)</script>\n')
    found = issues(site)
    messages = " ".join(found["markup.forbidden"])
    # rynz strips class/style from its own output, so only the script is left
    assert "script is not allowed" in messages


def test_titles_descriptions_and_draft_links(site: Path) -> None:
    write(site / "content" / "note" / "wip.md", "---\ntitle: WIP\ndraft: true\n---\n")
    write(site / "content" / "note" / "linker.md", "---\ntitle: Linker\n---\n[draft](/wip)\n")
    found = issues(site)
    assert "meta.title-length" in found and "meta.description-length" in found
    assert any("draft" in m for m in found["content.draft-linked"])


def test_rule_filter_and_ignore(site: Path) -> None:
    write(site / "rynz.yml", (site / "rynz.yml").read_text() + "check: {ignore: [meta.title-length]}\n")
    found = issues(site, only=["meta"])
    assert "meta.title-length" not in found
    assert set(found) <= {"meta.description-length", "meta.description-missing", "meta.duplicates",
                          "meta.title-duplicate", "meta.description-duplicate"}
