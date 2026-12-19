from __future__ import annotations

import json
from pathlib import Path

import pytest

from rynz.cli import main
from rynz.serve.hosts import is_public
from rynz.serve.server import make_server


def test_new_build_check_cycle(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-C", str(tmp_path), "new", "site", "--title", "My site"]) == 0
    folder = tmp_path / "site"
    assert (folder / ".gitignore").read_text().startswith("public/")
    assert main(["-C", str(folder), "build"]) == 0
    assert (folder / "public" / "hello-world.html").is_file()
    assert main(["-C", str(folder), "check", "--json"]) == 0
    out = capsys.readouterr().out
    assert json.loads(out[out.index("["): out.rindex("]") + 1]) is not None


def test_add_config_theme_initci_plugins_stats(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["-C", str(tmp_path), "new", "s"])
    s = str(tmp_path / "s")
    assert main(["-C", s, "add", "post", "A brand new post with a decent title"]) == 0
    draft = (tmp_path / "s" / "content" / "note" / "a-brand-new-post-with-a-decent-title.md").read_text()
    assert "draft: true" in draft and "type: post" in draft
    assert main(["-C", s, "config", "--explain", "seo.og_image"]) == 0
    assert main(["-C", s, "config", "--validate"]) == 0
    assert main(["-C", s, "theme", "eject", "post.html"]) == 0
    assert (tmp_path / "s" / "templates" / "post.html").is_file()
    assert main(["-C", s, "init-ci", "gitlab"]) == 0
    ci = (tmp_path / "s" / ".gitlab-ci.yml").read_text()
    assert 'GIT_DEPTH: "0"' in ci and "indexnow" not in ci  # ping job only when indexnow is on
    assert main(["-C", s, "plugins", "list"]) == 0
    assert main(["-C", s, "stats"]) == 0
    assert "llms" in capsys.readouterr().out


def test_errors_are_friendly(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-C", str(tmp_path), "build"]) == 1
    assert "rynz.yml not found" in capsys.readouterr().err


def test_ping_dry_run(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["-C", str(tmp_path), "new", "s"])
    folder = tmp_path / "s"
    cfg = folder / "rynz.yml"
    cfg.write_text(cfg.read_text() + "indexnow: {enabled: true, key: abcdef0123456789}\n")
    main(["-C", str(folder), "build"])
    assert (folder / "public" / "abcdef0123456789.txt").read_text() == "abcdef0123456789"
    assert main(["-C", str(folder), "ping", "--all", "--dry-run"]) == 0
    assert "https://example.com/hello-world" in capsys.readouterr().out


def test_serve_binds_locally_by_default(tmp_path: Path) -> None:
    from rynz.config.schema import defaults

    assert defaults()["serve"]["host"] == "127.0.0.1"
    assert not is_public("127.0.0.1") and is_public("0.0.0.0")
    server = make_server(tmp_path, "127.0.0.1", 0)
    try:
        assert server.server_address[0] == "127.0.0.1"
    finally:
        server.server_close()
