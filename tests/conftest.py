"""Shared fixtures: a tiny site written into a temp folder, and the example blog."""

from __future__ import annotations

import shutil
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "blog"


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
    return path


@pytest.fixture
def site(tmp_path: Path) -> Path:
    """A minimal valid site: rynz.yml, one post, one page."""
    write(tmp_path / "rynz.yml", """
        site:
          title: test.site
          url: https://test.site
          description: A test site.
        dates:
          source: frontmatter
    """)
    write(tmp_path / "content" / "note" / "hello.md", """
        ---
        title: Hello there
        description: First post.
        type: post
        tags: [a, b]
        created: 2025-01-02
        ---

        Hello **world**.
    """)
    write(tmp_path / "content" / "note" / "about.md", """
        ---
        title: About
        updated: 2025-01-01
        ---

        About page.
    """)
    return tmp_path


@pytest.fixture
def example(tmp_path: Path) -> Path:
    """A copy of examples/blog, safe to build into."""
    target = tmp_path / "blog"
    shutil.copytree(EXAMPLE, target, ignore=shutil.ignore_patterns("public", ".rynz"))
    return target
