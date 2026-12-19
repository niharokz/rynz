"""Find Markdown files under content/ and turn each into a Page. Files or folders starting with _ or . are skipped."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any

from rynz import log
from rynz.config import Config
from rynz.content.frontmatter import split
from rynz.content.page import KNOWN_FIELDS, Page
from rynz.errors import ContentError

HOME_FILE = "_index.md"
PARTIALS_DIR = "_partials"


def to_date(value: Any, path: Path, name: str) -> dt.date | None:
    if value is None or value == "":
        return None
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value).strip()[:10])
    except ValueError as exc:
        raise ContentError(f"`{name}` must be a date like 2026-12-19, got {value!r}", path) from exc


def to_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    return [str(v).strip() for v in value if str(v).strip()]


def toc_mode(value: Any) -> str:
    """Frontmatter or config toc value → "auto", "true" or "false"."""
    if value == "auto":
        return "auto"
    return "true" if value else "false"


def plain_summary(body: str, limit: int = 300) -> str:
    """First real paragraph of Markdown as plain text."""
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block or block.startswith(("#", "```", "~~~", "<", "|", "!", ">", "-", "*", "1.", "    ")):
            continue
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", block)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"[*_`~]+", "", text)
        text = re.sub(r"<[^>]+>", "", text)
        text = " ".join(text.split())
        if text:
            return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"
    return ""


def parse(path: Path, content_dir: Path, cfg: Config) -> Page | None:
    meta, body = split(path.read_text(encoding="utf-8"), path)
    rel = path.relative_to(content_dir)
    if meta is None:
        log.warn(f"{rel}: no frontmatter, skipped (add --- title: … --- at the top)")
        return None
    title = meta.get("title")
    if not title:
        heading = re.search(r"^#\s+(.+)$", body, re.M)
        if not heading:
            raise ContentError("`title` is required", path)
        title = heading.group(1).strip()
    kind = str(meta.get("type") or cfg.content.default_type)
    if kind not in ("post", "page"):
        raise ContentError(f"`type` must be post or page, got {kind!r}", path)
    toc = meta.get("toc")
    summary = str(meta.get("summary") or plain_summary(body))
    return Page(
        source=path,
        slug=str(meta.get("slug") or path.stem).strip("/"),
        title=str(title),
        body=body,
        meta=meta,
        type=kind,
        description=str(meta.get("description") or ""),
        summary=summary,
        created=to_date(meta.get("created", meta.get("date")), path, "created"),
        updated=to_date(meta.get("updated"), path, "updated"),
        tags=to_list(meta.get("tags")),
        draft=bool(meta.get("draft", False)),
        template=meta.get("template"),
        image=str(meta.get("image") or ""),
        aliases=to_list(meta.get("aliases")),
        noindex=bool(meta.get("noindex", False)),
        nofeed=bool(meta.get("nofeed", False)),
        toc_mode=toc_mode(toc) if "toc" in meta else "",
        pinned=bool(meta.get("pinned", False)),
        series_name=str(meta.get("series") or ""),
        data_file=str(meta.get("data") or ""),
        stale_after=int(meta["stale_after"]) if meta.get("stale_after") else None,
        head=str(meta.get("head") or ""),
        folder=rel.parent.as_posix() if rel.parent != Path(".") else "",
        extra={k: v for k, v in meta.items() if k not in KNOWN_FIELDS},
    )


def discover(cfg: Config, drafts: bool = False) -> tuple[list[Page], list[Page]]:
    """(published pages, drafts). Drafts are returned separately so `check` can spot links to them."""
    content = cfg.folder("content")
    if not content.is_dir():
        raise ContentError("content folder not found", content)
    pages: list[Page] = []
    hidden: list[Page] = []
    for path in sorted(content.rglob("*.md")):
        if any(part.startswith((".", "_")) for part in path.relative_to(content).parts):
            continue
        page = parse(path, content, cfg)
        if page is None:
            continue
        if page.draft and not drafts:
            hidden.append(page)
            continue
        pages.append(page)
    return pages, hidden


def read_home(cfg: Config) -> tuple[dict[str, Any], str]:
    """Frontmatter and body of content/_index.md (both optional)."""
    path = cfg.folder("content") / HOME_FILE
    if not path.is_file():
        return {}, ""
    meta, body = split(path.read_text(encoding="utf-8"), path)
    return meta or {}, body


def read_partial(cfg: Config, name: str) -> tuple[Path | None, str]:
    """A file from content/_partials by name, with or without extension."""
    folder = cfg.folder("content") / PARTIALS_DIR
    for candidate in (folder / name, folder / f"{name}.md"):
        if candidate.is_file():
            return candidate, candidate.read_text(encoding="utf-8")
    return None, ""
