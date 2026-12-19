"""Plan the move from a rynz 2.0 site (config.yml) to 2.1 (rynz.yml): config mapping, file moves, frontmatter.

`plan()` only reads; rynz.cli.migrate applies the plan. Nothing is deleted: leftovers are listed.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from rynz.content.frontmatter import split

V1_KEYS = {"desc": "description", "mail": "email", "home_path": "paths.output", "content_path": "paths.content",
           "resource_path": "paths.static", "home_md": "partials.home", "header_md": "partials.header",
           "footer_md": "partials.footer", "note_template": "templates.note", "home_template": "templates.home",
           "feed_template": "feed.template"}
DROPPED = {"css", "fav", "pht", "site-title", "homefooter", "image", "theme", "templates", "partials", "posts",
           "paths", "markdown", "feed", "sitemap", "robots", "tags", "archive", "redirects", "opml", "gemini",
           "plugins", "menu", "footer_menu", "reading_speed", "urls", "title", "url", "description", "author",
           "email", "language"}


@dataclass
class Move:
    src: Path
    dest: Path


@dataclass
class Rewrite:
    path: Path
    meta: dict[str, Any]
    body: str
    changes: list[str]


@dataclass
class Plan:
    root: Path
    config: dict[str, Any] = field(default_factory=dict)
    moves: list[Move] = field(default_factory=list)
    rewrites: list[Rewrite] = field(default_factory=list)
    new_files: dict[Path, str] = field(default_factory=dict)
    leftovers: list[str] = field(default_factory=list)       # files you can delete
    notes: list[str] = field(default_factory=list)


def _set(data: dict[str, Any], dotted: str, value: Any) -> None:
    node = data
    parts = dotted.split(".")
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = value


def _get(data: dict[str, Any], dotted: str, default: Any = None) -> Any:
    node: Any = data
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def _flag(raw: dict[str, Any], name: str) -> dict[str, Any]:
    value = raw.get(name, {})
    return {"enabled": value} if isinstance(value, bool) else (value if isinstance(value, dict) else {})


def _upgrade_v1(raw: dict[str, Any]) -> dict[str, Any]:
    out = dict(raw)
    for old, new in V1_KEYS.items():
        if old in raw:
            _set(out, new, raw[old])
    if "site-title" in raw and "title" not in raw:
        out["title"] = raw["site-title"]
    return out


def _menu(items: Any) -> list[dict[str, str]]:
    return [{"title": str(i.get("title") or i.get("name") or i["url"]), "url": str(i["url"])}
            for i in items or [] if isinstance(i, dict) and i.get("url")]


def _llms_about(path: Path) -> list[str]:
    """Read ABOUT = [...] from a 2.0 llms.py plugin without running it."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "ABOUT" for t in node.targets):
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                return []
            return [str(v) for v in value] if isinstance(value, list) else []
    return []


def _list_titles(template: Path) -> dict[str, tuple[str, str]]:
    """Archive/tags/tag titles hard-coded in a 2.0 list template (set doc_title / doc_desc)."""
    if not template.is_file():
        return {}
    text = re.sub(r'"\s*~\s*list_tag\s*~\s*"', "{tag}", template.read_text(encoding="utf-8"))
    titles = re.findall(r'set doc_title = "([^"]*)"', text)
    descs = re.findall(r'set doc_desc = "([^"]*)"', text)
    if len(titles) != 3 or len(descs) != 3:
        return {}
    return dict(zip(("archive", "tags", "tag"), zip(titles, descs, strict=False), strict=False))


def _jsonld_person(head: Path) -> dict[str, Any]:
    if not head.is_file():
        return {}
    text = head.read_text(encoding="utf-8")
    out: dict[str, Any] = {}
    job = re.search(r'"jobTitle"\s*:\s*"([^"]+)"', text)
    if job:
        out["job_title"] = job.group(1)
    same = re.search(r'"sameAs"\s*:\s*\[([^\]]*)\]', text)
    if same:
        out["same_as"] = re.findall(r'"([^"]+)"', same.group(1))
    return out


def plan(root: Path) -> Plan:
    old_path = root / "config.yml"
    raw = _upgrade_v1(yaml.safe_load(old_path.read_text(encoding="utf-8")) or {})
    p = Plan(root=root)
    cfg: dict[str, Any] = {}
    paths = raw.get("paths") or {}
    content_dir = root / paths.get("content", "content")
    static_name = paths.get("static", "static")
    static_dir = root / static_name
    templates_dir = root / paths.get("templates", "template")

    # site identity
    _set(cfg, "site.title", raw.get("title", ""))
    if raw.get("site-title") and raw.get("site-title") != raw.get("title"):
        _set(cfg, "site.name", raw["site-title"])
    _set(cfg, "site.description", raw.get("description", ""))
    _set(cfg, "site.url", str(raw.get("url", "")).rstrip("/"))
    _set(cfg, "site.language", raw.get("language", "en"))
    author = {"name": raw.get("author", ""), "email": raw.get("email", "")}
    author.update(_jsonld_person(templates_dir / "head.html"))
    about_slug = next((s for s in ("about", "me") if list(content_dir.rglob(f"{s}.md"))), "")
    if about_slug:
        author["url"] = f"/{about_slug}"
    _set(cfg, "site.author", {k: v for k, v in author.items() if v})
    logo = raw.get("image") or (f"/{raw['pht']}" if raw.get("pht") else "")
    if logo:
        _set(cfg, "site.logo", logo)
    if static_name != "static":
        _set(cfg, "paths.static", static_name)
    for key in ("content", "output", "data"):
        if paths.get(key) and paths[key] != {"content": "content", "output": "public", "data": "data"}[key]:
            _set(cfg, f"paths.{key}", paths[key])

    # content and dates
    _set(cfg, "content.urls", raw.get("urls", "flat"))
    _set(cfg, "content.sort", "updated")
    if raw.get("reading_speed"):
        _set(cfg, "content.reading_speed", raw["reading_speed"])
    _set(cfg, "dates.show", "updated")

    # navigation
    if raw.get("menu"):
        _set(cfg, "navigation.menu", _menu(raw["menu"]))
    if raw.get("footer_menu"):
        _set(cfg, "navigation.footer", _menu(raw["footer_menu"]))

    # markdown
    md = raw.get("markdown") or {}
    highlight = md.get("highlight")
    if isinstance(highlight, dict) and highlight.get("enabled") is False:
        p.notes.append("markdown highlighting was off (it wrote style=); 2.1 highlights without classes or styles, "
                       "so it is on now")

    # SEO
    custom_head = (templates_dir / "head.html").is_file()
    _set(cfg, "seo.title_template", "{title}" if custom_head else "{title} · {site.title}")
    if (static_dir / "og.png").is_file():
        _set(cfg, "seo.default_image", "/og.png")
    _set(cfg, "seo.og_image", "auto")
    p.notes.append("seo.og_image: auto draws a card per page — install rynz[images] (Pillow) where you build")

    # feeds, lists
    feed = _flag(raw, "feed")
    rss: dict[str, Any] = {}
    for key in ("enabled", "output", "limit", "full_content"):
        if key in feed:
            rss[key] = feed[key]
    if rss:
        _set(cfg, "feeds.rss", rss)
    if feed.get("tag_feeds"):
        _set(cfg, "feeds.per_tag", True)
    titles = _list_titles(templates_dir / (raw.get("templates") or {}).get("list", "list.html"))
    tags = _flag(raw, "tags")
    if tags:
        _set(cfg, "tags.enabled", bool(tags.get("enabled", False)))
        if tags.get("path"):
            _set(cfg, "tags.path", tags["path"])
    archive = _flag(raw, "archive")
    if archive:
        _set(cfg, "archive.enabled", bool(archive.get("enabled", False)))
        if archive.get("output"):
            _set(cfg, "archive.output", archive["output"])
    if titles:
        _set(cfg, "archive.title", titles["archive"][0])
        _set(cfg, "archive.description", titles["archive"][1])
        _set(cfg, "tags.title", titles["tags"][0])
        _set(cfg, "tags.description", titles["tags"][1])
        _set(cfg, "tags.tag_title", titles["tag"][0])
        _set(cfg, "tags.tag_description", titles["tag"][1])
        p.notes.append("archive and tag page titles/descriptions copied from your list template")
    for name in ("sitemap", "robots", "redirects"):
        flag = _flag(raw, name)
        if flag.get("enabled") is False:
            _set(cfg, f"{name}.enabled", False)
    opml = _flag(raw, "opml")
    if opml.get("enabled"):
        _set(cfg, "opml", {k: v for k, v in opml.items() if k in ("enabled", "data", "output")})

    # site scripts that become built-in features
    posts_tag = (raw.get("posts") or {}).get("tag", "note")
    extra_plugins = []
    for plugin in raw.get("plugins") or []:
        path = root / str(plugin)
        if str(plugin).endswith("llms.py"):
            about = _llms_about(path)
            _set(cfg, "llms", {"enabled": True, "about": about} if about else {"enabled": True})
            p.leftovers.append(str(plugin))
            p.notes.append(f"{plugin} → llms: enabled (built in)")
        else:
            extra_plugins.append(plugin)
            p.notes.append(f"plugin {plugin} kept: check it against the 2.1 plugin API (hooks were renamed)")
    if extra_plugins:
        _set(cfg, "plugins", extra_plugins)
    if (root / "gem.py").is_file() or _flag(raw, "gemini").get("enabled"):
        _set(cfg, "gemini.enabled", True)
        header = content_dir / "_partials" / "gemini-header.gmi"
        if not header.exists():
            p.new_files[header] = f"# {raw.get('site-title') or raw.get('title', '')}\n\n{raw.get('description', '')}\n"
        if (root / "gem.py").is_file():
            p.leftovers.append("gem.py")
            p.notes.append("gem.py → gemini: enabled (posts only); edit content/_partials/gemini-header.gmi")
    key_files = [f for f in static_dir.glob("*.txt") if re.fullmatch(r"[0-9a-fA-F-]{8,128}", f.stem)
                 and f.read_text(encoding="utf-8", errors="ignore").strip() == f.stem]
    if key_files or (root / "ci" / "indexnow.py").is_file():
        if key_files:
            _set(cfg, "indexnow", {"enabled": True, "key": key_files[0].stem})
            p.leftovers.append(f"{static_name}/{key_files[0].name}")
        if (root / "ci" / "indexnow.py").is_file():
            p.leftovers.append("ci/indexnow.py")
        p.notes.append("ci/indexnow.py → indexnow: enabled + `rynz ping` (built in)")
    if (static_dir / "humans.txt").is_file():
        _set(cfg, "humans_txt.enabled", True)
        p.leftovers.append(f"{static_name}/humans.txt")
    sec = static_dir / ".well-known" / "security.txt"
    if sec.is_file():
        contact = re.search(r"^Contact:\s*(\S+)", sec.read_text(encoding="utf-8"), re.M)
        if contact:
            _set(cfg, "security_txt", {"enabled": True, "contact": contact.group(1)})
            p.leftovers.append(f"{static_name}/.well-known/security.txt")
    if (templates_dir / "robots.txt").is_file():
        _set(cfg, "robots.ai", "allow")
    ci = root / ".gitlab-ci.yml"
    if ci.is_file() and "pages:" in ci.read_text(encoding="utf-8"):
        _set(cfg, "hosting.target", "gitlab-pages")
        text = ci.read_text(encoding="utf-8")
        if "rcssmin" in text or "indexnow.py" in text or "GIT_DEPTH" not in text:
            p.notes.append(".gitlab-ci.yml: replace it with `rynz init-ci gitlab --force` (full git history, "
                           "no minify step, built-in ping)")

    # partials → content/_index.md and content/_partials/
    partials = {**{"home": "content/home.md", "header": "content/header.md", "footer": "content/footer.md"},
                **(raw.get("partials") or {})}
    targets = {"home": content_dir / "_index.md", "header": content_dir / "_partials" / "header.md",
               "footer": content_dir / "_partials" / "footer.md"}
    for name, rel in partials.items():
        src = root / str(rel)
        if name in targets and src.is_file() and src != targets[name]:
            p.moves.append(Move(src, targets[name]))
    if raw.get("homefooter"):
        p.new_files[content_dir / "_partials" / "home-footer.md"] = str(raw["homefooter"]).strip() + "\n"
        p.notes.append("homefooter → content/_partials/home-footer.md (the nss theme shows it under the home page)")

    # frontmatter of every note
    moved = {m.src.resolve() for m in p.moves}
    for path in sorted(content_dir.rglob("*.md")):
        rel_parts = path.relative_to(content_dir).parts
        if path.resolve() in moved or any(part.startswith(("_", ".")) for part in rel_parts):
            continue
        meta, body = split(path.read_text(encoding="utf-8"), path)
        if meta is None:
            continue
        new = dict(meta)
        changes = []
        if "subtitle" in new:
            sub = new.pop("subtitle")
            if not new.get("description"):
                new["description"] = sub
            changes.append("subtitle → description")
        if "date" in new and "updated" not in new:
            new["updated"] = new.pop("date")
            changes.append("date → updated")
        raw_tags = new.get("tags")
        tag_list = [t.strip() for t in raw_tags.split(",")] if isinstance(raw_tags, str) else list(raw_tags or [])
        is_post = posts_tag is None or posts_tag in tag_list
        if posts_tag and posts_tag in tag_list:
            new["tags"] = [t for t in tag_list if t != posts_tag]
            changes.append(f"tag {posts_tag} removed")
        if is_post and new.get("type") != "post":
            new["type"] = "post"
            changes.append("type: post")
        if "showInHome" in new:
            new.pop("showInHome")
            changes.append("showInHome removed")
        if changes:
            ordered: dict[str, Any] = {k: new[k] for k in ("title", "description", "type") if k in new}
            ordered.update({k: v for k, v in new.items() if k not in ordered})
            p.rewrites.append(Rewrite(path, ordered, body, changes))

    p.config = cfg
    if templates_dir.is_dir():
        p.leftovers.append(f"{templates_dir.name}/ (2.1 uses the nss theme; eject templates with "
                           "`rynz theme eject <file>` to customise)")
        p.notes.append(f"your old templates in {templates_dir.name}/ are no longer used")
    for folder, replaced in (("plugins", "llms.py"), ("ci", "indexnow.py")):
        scripts = {f.name for f in (root / folder).glob("*.py")} if (root / folder).is_dir() else set()
        if scripts == {replaced}:
            p.leftovers = [item for item in p.leftovers if item != f"{folder}/{replaced}"] + [f"{folder}/"]
    if (root / ".rynz-cache.json").exists():
        p.leftovers.append(".rynz-cache.json (and `git rm --cached .rynz-cache.json` if it was committed)")
    unknown = sorted(set(raw) - DROPPED - set(V1_KEYS))
    if unknown:
        _set(cfg, "extra", {k: raw[k] for k in unknown})
        p.notes.append("kept under extra: " + ", ".join(unknown))
    for key in ("css", "fav", "pht"):
        if key in raw:
            p.notes.append(f"`{key}` dropped: the theme links its stylesheet and icons itself")
    return p
