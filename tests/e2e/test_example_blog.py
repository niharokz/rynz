"""Build examples/blog and compare key files with tests/e2e/expected/ (RYNZ_UPDATE_SNAPSHOTS=1 refreshes them)."""

from __future__ import annotations

import datetime as dt
import os
import re
from pathlib import Path

import pytest

from rynz.build.pipeline import Builder
from rynz.check.engine import run_checks
from rynz.config import load

EXPECTED = Path(__file__).resolve().parent / "expected"
SNAPSHOTS = ["index.html", "second-post.html", "notes.html", "tags/meta.html", "rss.xml", "sitemap.xml",
             "robots.txt", "llms.txt", "gem/index.gmi", "_redirects"]
TODAY = dt.date(2026, 1, 1)


def normalise(text: str) -> str:
    return re.sub(r"nss\.[0-9a-f]{8}\.css", "nss.HASH.css", text)


@pytest.fixture
def built(example: Path) -> Path:
    return Builder(example, today=TODAY).build().out


@pytest.mark.parametrize("name", SNAPSHOTS)
def test_snapshot(built: Path, name: str) -> None:
    actual = normalise((built / name).read_text(encoding="utf-8"))
    expected = EXPECTED / name
    if os.environ.get("RYNZ_UPDATE_SNAPSHOTS"):
        expected.parent.mkdir(parents=True, exist_ok=True)
        expected.write_text(actual, encoding="utf-8")
    assert actual == expected.read_text(encoding="utf-8")


def test_example_passes_strict_check(built: Path, example: Path) -> None:
    cfg = load(example)
    report = run_checks(cfg, built)
    assert not report.failed(strict=True), [f"{i.file}: {i.message}" for i in report.issues]


def test_draft_not_built(built: Path) -> None:
    assert not (built / "draft-post.html").exists()
