"""images.responsive — local PNG/JPEG images become <picture> with WebP sizes (needs rynz[images])."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from rynz import images
from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.content.page import Page
from rynz.markdown.html_utils import outside_pre, parse_attrs
from rynz.markdown.images import local_file
from rynz.plugins.api import PluginAPI

NAME = "responsive_images"
IMG_RE = re.compile(r"(?<!<picture>)<img\b([^>]*)>")


def enabled(config: Config) -> bool:
    return bool(config.images.responsive)


def register(api: PluginAPI) -> None:
    ready = images.available()
    wanted: dict[str, tuple[Path, int]] = {}
    state = {"skipped": False}
    _config: list[Config] = []

    @api.hook("markdown_rendered")
    def pictures(page: Page, html: str) -> str:
        if page.source is None:
            return html
        from rynz.images.sizes import RASTER, variant_path, widths_for

        cfg = _config[0]
        statics = [cfg.folder("static")]

        def repl(match: re.Match[str]) -> str:
            attrs = parse_attrs(match.group(1))
            src = attrs.get("src", "")
            path = local_file(src, statics, page.source.parent if page.source else None)
            if path is None or path.suffix.lower() not in RASTER or not src.startswith("/") \
                    or not attrs.get("width", "").isdigit():
                return match.group()
            if not ready:
                state["skipped"] = True
                return match.group()
            srcset = []
            for width in widths_for(int(attrs["width"]), list(cfg.images.sizes)):
                out = variant_path(src, width)
                wanted[out] = (path, width)
                srcset.append(f"{out} {width}w")
            return (f'<picture><source type="image/webp" srcset="{", ".join(srcset)}" '
                    f'sizes="(min-width: 46rem) 46rem, 100vw">{match.group()}</picture>')

        return outside_pre(html, lambda part: IMG_RE.sub(repl, part))

    @api.hook("config_loaded")
    def keep(config: Config) -> None:
        _config.clear()
        _config.append(config)
        wanted.clear()

    @api.generator
    def variants(site: Any, ctx: Any) -> Iterator[OutputFile]:
        if state["skipped"]:
            ctx.notice(images.NOTICE)
            return
        from rynz.images.sizes import webp

        for out, (path, width) in sorted(wanted.items()):
            yield OutputFile(out, webp(path, width, ctx.cache_dir / "images"), kind="asset")
