"""SEO helpers for rynz/head.html: the page <title>, description and social image."""

from __future__ import annotations

from typing import Any

from rynz.config import Config
from rynz.content.page import Page
from rynz.plugins.api import PluginAPI

NAME = "seo"


def enabled(config: Config) -> bool:
    return True


class _Fmt(dict[str, Any]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def page_title(page: Page, site: Any) -> str:
    if page.type == "home":
        return str(site.name)
    template = str(site.config.seo.title_template)
    try:
        return template.format_map(_Fmt(title=page.title, site=site))
    except (AttributeError, IndexError, ValueError):
        return page.title


def social_image(page: Page, site: Any) -> str:
    """Absolute URL of the page's social image, or ''."""
    seo = site.config.seo
    image = page.image or page.og_image
    if not image and seo.og_image not in ("auto", "off"):
        image = str(seo.og_image)
    image = image or str(seo.default_image) or site.logo
    return site.absolute(image) if image else ""


def register(api: PluginAPI) -> None:
    api.template_global("page_title")(page_title)
    api.template_global("social_image")(social_image)
