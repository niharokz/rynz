from __future__ import annotations

from pathlib import Path

import pytest

from rynz.config import load
from rynz.config.explain import explain, reference_markdown
from rynz.config.loader import key_lines
from rynz.config.schema import defaults, walk
from rynz.errors import BuildError, ConfigError
from tests.conftest import write


def test_defaults_and_attribute_access(site: Path) -> None:
    cfg = load(site)
    assert cfg.site.title == "test.site"
    assert cfg.site.name == "test.site"  # name falls back to title
    assert cfg.content.urls == "clean"
    assert cfg["feeds"]["rss"]["enabled"] is True
    assert cfg.folder("content") == (site / "content").resolve()


def test_shorthand_expands(site: Path) -> None:
    write(site / "rynz.yml", "site: {title: t, url: 'https://t.t'}\nllms: true\nfeeds: {atom: true}\n")
    cfg = load(site)
    assert cfg.llms.enabled is True
    assert cfg.feeds.atom.enabled is True


@pytest.mark.parametrize(("yaml_text", "needle"), [
    ("site: {title: t, url: 'https://t.t'}\ncontent: {urls: short}\n", "expected one of clean, pretty, flat"),
    ("site: {title: t, url: 'https://t.t'}\nsitemapp: {}\n", "did you mean `sitemap`"),
    ("site: {title: t, url: 't.t'}\n", "must start with https://"),
    ("site: {url: 'https://t.t'}\n", "is required"),
    ("site: {title: t, url: 'https://t.t'}\nhome: {limit: many}\n", "expected a number"),
])
def test_validation_messages(site: Path, yaml_text: str, needle: str) -> None:
    write(site / "rynz.yml", yaml_text)
    with pytest.raises((ConfigError, BuildError)) as exc:
        load(site)
    text = str(exc.value) + " ".join(str(e) for e in getattr(exc.value, "errors", []))
    assert needle in text


def test_error_names_line(site: Path) -> None:
    write(site / "rynz.yml", "site:\n  title: t\n  url: 'https://t.t'\ncontent:\n  urls: nope\n")
    with pytest.raises(ConfigError) as exc:
        load(site)
    assert exc.value.line == 5
    assert exc.value.key == "content.urls"


def test_legacy_config_is_detected(tmp_path: Path) -> None:
    write(tmp_path / "config.yml", "title: x\n")
    with pytest.raises(ConfigError, match="rynz migrate"):
        load(tmp_path)


def test_key_lines() -> None:
    assert key_lines("a:\n  b: 1\nc: 2\n") == {"a": 1, "a.b": 2, "c": 3}


def test_explain_and_reference() -> None:
    assert "auto" in explain("seo.og_image")
    assert "section" in explain("feeds")
    ref = reference_markdown()
    assert "`site.url`" in ref and "## check" in ref
    assert len(walk()) > 80
    assert defaults()["serve"]["host"] == "127.0.0.1"
