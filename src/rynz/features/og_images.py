"""seo.og_image: auto — a 1200×630 card per page at /og/<slug>.png (needs rynz[images])."""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from typing import Any

from rynz import __version__, images
from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.page import Page
from rynz.plugins.api import PluginAPI

NAME = "og_images"


def enabled(config: Config) -> bool:
    return config.seo.og_image == "auto"


def card_path(page: Page) -> str:
    return f"/og/{'index' if page.type == 'home' else page.slug.replace('/', '-')}.png"


def register(api: PluginAPI) -> None:
    ready = images.available()

    @api.hook("page_loaded")
    def assign(page: Page, config: Config) -> None:
        if ready and not page.image and not page.noindex:
            page.og_image = card_path(page)

    @api.generator
    def cards(site: Any, ctx: Any) -> Iterator[OutputFile]:
        if not ready:
            ctx.notice(images.NOTICE)
            return
        from rynz.images.og_card import Colors, draw

        cfg = site.config
        accent = ctx.theme.options.get("accent") or Colors.accent
        colors = Colors(accent=accent)
        logo = (cfg.folder("static") / site.logo.lstrip("/")) if site.logo else None
        if logo is not None and not logo.is_file():
            logo = ctx.theme.static / site.logo.lstrip("/")
        cache = ctx.cache_dir / "og"
        for page in [site.home, *site.pages]:
            if page is None or not page.og_image:
                continue
            stamp = f"{page.title}|{site.name}|{site.url}|{accent}|{cfg.images.og_font}|{__version__}"
            if logo is not None and logo.is_file():
                stamp += f"|{logo.stat().st_mtime_ns}"
            key = hashlib.sha256(stamp.encode()).hexdigest()[:20]
            cached = cache / f"{key}.png"
            if cached.is_file():
                data = cached.read_bytes()
            else:
                data = draw(page.title, site.name, site.url, logo if logo and logo.is_file() else None, colors,
                            str(cfg.images.og_font))
                cache.mkdir(parents=True, exist_ok=True)
                cached.write_bytes(data)
            yield OutputFile(page.og_image, data, kind="asset")
