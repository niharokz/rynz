"""Turn a page into an output file path and a site URL, following content.permalink and content.urls."""

from __future__ import annotations

from typing import Any

from rynz.content.page import Page
from rynz.errors import ContentError


def output_for(path: str, style: str) -> tuple[str, str]:
    """(file inside the output folder, site-relative URL) for a slug-like path such as `tags/linux`."""
    path = path.strip("/")
    if path in ("", "index"):
        return "index.html", "/"
    if path == "404":
        return "404.html", "/404"
    if style == "pretty":
        return f"{path}/index.html", f"/{path}/"
    if style == "clean":
        return f"{path}.html", f"/{path}"
    return f"{path}.html", f"/{path}.html"


def permalink_path(page: Page, pattern: str) -> str:
    """Apply the permalink pattern; {folder} is the note's sub-folder inside content/."""
    date = page.created or page.updated
    path = pattern.format(
        slug=page.slug,
        year=f"{date.year:04d}" if date else "",
        month=f"{date.month:02d}" if date else "",
        folder=page.folder,
    )
    return "/".join(part for part in path.split("/") if part)


def file_path_to_url(path: str, style: str) -> str:
    """An output file path back to its URL (used for static .html links)."""
    if path.endswith("index.html"):
        return "/" + path[: -len("index.html")]
    if path.endswith(".html") and style in ("clean", "pretty"):
        return output_for(path[:-5], style)[1]
    return "/" + path


def assign(pages: list[Page], cfg: Any) -> list[ContentError]:
    """Set output/url/permalink on every page; returns clashes (two pages writing the same file)."""
    seen: dict[str, Page] = {}
    errors: list[ContentError] = []
    for page in pages:
        path = permalink_path(page, cfg.content.permalink) if page.slug != "404" else "404"
        page.output, page.url = output_for(path, cfg.content.urls)
        page.permalink = cfg.site.url + page.url
        if page.slug == "404":
            page.noindex, page.nofeed = True, True
        if page.output in seen and not page.draft:
            errors.append(ContentError(f"`{page.output}` is also written by {seen[page.output].source}", page.source))
        seen[page.output] = page
    return errors
