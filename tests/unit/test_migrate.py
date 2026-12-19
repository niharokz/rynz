from __future__ import annotations

from pathlib import Path

import yaml

from rynz.cli import main
from rynz.config import load
from tests.conftest import write


def make_v20(root: Path) -> None:
    write(root / "config.yml", """
        title: old.site
        url: https://old.site
        description: An old site.
        author: Ada
        email: ada@old.site
        site-title: the old site
        urls: clean
        posts:
          tag: home
        paths:
          static: resource
          templates: template
        tags: {enabled: true, path: tags}
        archive: {enabled: true, output: notes}
        markdown:
          highlight:
            enabled: false
        plugins:
          - plugins/llms.py
        homefooter: '<p>badges</p>'
        css: nss.css
    """)
    write(root / "content" / "home.md", "Hello home.")
    write(root / "content" / "header.md", "<nav><a href='/'>home</a></nav>")
    write(root / "content" / "note" / "post.md",
          "---\ntitle: A post\nsubtitle: The sub\ntags: [home, linux]\ndate: 2024-02-03\n---\nBody\n")
    write(root / "content" / "note" / "page.md", "---\ntitle: A page\nsubtitle: Sub\ndate: 2024-01-01\n---\nP\n")
    write(root / "plugins" / "llms.py", "ABOUT = ['page']\ndef register(r):\n    pass\n")
    write(root / "ci" / "indexnow.py", "print('x')\n")
    write(root / "gem.py", "print('gem')\n")
    write(root / "resource" / "0123456789abcdef.txt", "0123456789abcdef")
    write(root / "resource" / "humans.txt", "/* TEAM */")
    write(root / "template" / "head.html", '"jobTitle": "Lead", "sameAs": ["https://gitlab.com/x"]')


def test_migrate_converts_everything(tmp_path: Path) -> None:
    make_v20(tmp_path)
    assert main(["-C", str(tmp_path), "migrate", "--dry-run"]) == 0
    assert (tmp_path / "config.yml").exists()
    assert main(["-C", str(tmp_path), "migrate", "--force"]) == 0
    cfg = yaml.safe_load((tmp_path / "rynz.yml").read_text())
    assert cfg["site"]["name"] == "the old site"
    assert cfg["site"]["author"] == {"name": "Ada", "email": "ada@old.site", "job_title": "Lead",
                                     "same_as": ["https://gitlab.com/x"]}
    assert cfg["paths"]["static"] == "resource"
    assert cfg["llms"] == {"enabled": True, "about": ["page"]}
    assert cfg["indexnow"] == {"enabled": True, "key": "0123456789abcdef"}
    assert cfg["gemini"]["enabled"] and cfg["humans_txt"]["enabled"]
    assert (tmp_path / "content" / "_index.md").read_text() == "Hello home."
    assert (tmp_path / "content" / "_partials" / "header.md").is_file()
    assert (tmp_path / "content" / "_partials" / "home-footer.md").read_text().strip() == "<p>badges</p>"
    post = (tmp_path / "content" / "note" / "post.md").read_text()
    assert "type: post" in post and "description: The sub" in post and "updated: 2024-02-03" in post
    assert "home" not in post.split("---")[1].split("tags:")[1].split("\n")[0]
    assert "type: post" not in (tmp_path / "content" / "note" / "page.md").read_text()
    assert ".rynz/" in (tmp_path / ".gitignore").read_text()
    load(tmp_path)  # the new config is valid
    assert main(["-C", str(tmp_path), "build"]) == 0
    out = tmp_path / "public"
    assert (out / "post.html").is_file() and (out / "page.html").is_file()
    assert "badges" in (out / "index.html").read_text()
    assert (out / "gem" / "log" / "post.gmi").is_file()


def test_migrate_refuses_twice(tmp_path: Path) -> None:
    make_v20(tmp_path)
    main(["-C", str(tmp_path), "migrate", "--force"])
    assert main(["-C", str(tmp_path), "migrate", "--force"]) == 1
