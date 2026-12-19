"""The build: config → pages → Markdown → site → templates → generators → files on disk.

Hooks fire in this order: config_loaded, page_loaded, markdown_rendered, page_rendered, site_built, after_write.
"""

from __future__ import annotations

import datetime as dt
import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rynz import config as config_mod
from rynz import log
from rynz.build import assets, writer
from rynz.build.outputs import OutputFile
from rynz.build.site import Site
from rynz.config import Config
from rynz.content import collections, dates, loader
from rynz.content import data as data_mod
from rynz.content.page import Page
from rynz.content.urls import assign as assign_urls
from rynz.content.urls import output_for
from rynz.errors import BuildError, RynzError
from rynz.markdown import Rendered, Renderer, word_count
from rynz.plugins import loader as plugin_loader
from rynz.plugins.api import PluginAPI
from rynz.render import context as ctx_mod
from rynz.render import theme as theme_mod
from rynz.render.context import Feed, ListView, Partials
from rynz.render.env import Templates

CACHE_DIR = ".rynz"


@dataclass
class BuildResult:
    site: Site
    files: dict[str, OutputFile]
    written: list[str]
    out: Path
    seconds: float
    overlaps: list[str] = field(default_factory=list)


class BuildContext:
    """What generators get as their second argument: rendering and URL helpers."""

    def __init__(self, cfg: Config, site: Site, templates: Templates, renderer: Renderer, partials: Partials,
                 manifest: dict[str, str], theme: theme_mod.Theme, cache_dir: Path):
        self.config = cfg
        self.site = site
        self.templates = templates
        self.renderer = renderer
        self.partials = partials
        self.manifest = manifest
        self.theme = theme
        self.cache_dir = cache_dir
        self.listed: list[Page] = []           # virtual pages (archive, tags…) for the sitemap
        self.notices: list[str] = []

    def output_for(self, path: str) -> tuple[str, str]:
        return output_for(path, self.config.content.urls)

    def virtual(self, path: str, title: str, description: str = "", kind: str = "list") -> Page:
        page = Page(source=None, slug=path, title=title, description=description, type=kind)
        page.output, page.url = self.output_for(path)
        page.permalink = self.site.absolute(page.url)
        return page

    def render(self, template: str, page: Page, listing: ListView | None = None,
               extra_feeds: list[Feed] | None = None, **extra: Any) -> str:
        theme = {**self.theme.options, "name": self.theme.name, "stylesheet": self.theme.stylesheet}
        context = ctx_mod.build(self.site, page, self.partials, listing, extra_feeds, theme=theme, **extra)
        return self.templates.render(template, **context)

    def markdown(self, text: str, source: Path | None = None) -> Rendered:
        return self.renderer.render(text, source)

    def notice(self, message: str) -> None:
        """A one-time message shown after the build (e.g. a missing optional extra)."""
        if message not in self.notices:
            self.notices.append(message)


class Builder:
    def __init__(self, root: Path | str = ".", drafts: bool | None = None, incremental: bool = False,
                 out: str | None = None, today: dt.date | None = None):
        self.root = Path(root)
        self.drafts = drafts
        self.incremental = incremental
        self.out_override = out
        self.today = today or dt.date.today()
        self.errors: list[RynzError] = []

    # pipeline ---------------------------------------------------------------
    def build(self) -> BuildResult:
        start = time.perf_counter()
        self.errors = []
        cfg = config_mod.load(self.root)
        out = writer.safe_output_dir(cfg, self.out_override)
        cache_dir = cfg.root / CACHE_DIR
        api, _ = plugin_loader.load(cfg)
        api.emit("config_loaded", cfg)
        theme = theme_mod.load(cfg)
        drafts = cfg.content.drafts if self.drafts is None else self.drafts

        pages, hidden = loader.discover(cfg, drafts=drafts)
        dates.apply(pages + hidden, cfg, cache_dir)
        self._assign_urls(pages + hidden, cfg)
        for page in pages:
            api.emit("page_loaded", page, cfg)

        static_files, manifest = assets.collect(theme, cfg.folder("static"), cfg.assets.fingerprint,
                                                cfg.build.fingerprint_keep_original,
                                                list(cfg.build.fingerprint_exclude))
        renderer = Renderer(cfg, [cfg.folder("static"), theme.static], self._resolver(pages, cfg))
        for page in pages:
            self._render_markdown(page, renderer, api, cfg)

        site = self._site(cfg, pages, hidden, renderer)
        if site.home is not None:
            api.emit("page_loaded", site.home, cfg)
        partials = Partials(header=self._partial(cfg, renderer, "header"),
                            footer=self._partial(cfg, renderer, "footer"))
        templates = Templates(cfg, theme, api.filters, self._globals(api, cfg, manifest, renderer, site), self.today)
        ctx = BuildContext(cfg, site, templates, renderer, partials, manifest, theme, cache_dir)

        files: dict[str, OutputFile] = {}
        for page in [site.home, *site.pages] if site.home else site.pages:
            html = self._render_page(page, ctx, api)
            if html is not None:
                files[page.output] = OutputFile(page.output, html, kind="page")
        if "404.html" not in files and templates.exists("404.html"):
            missing = ctx.virtual("404", "Page not found", kind="404")
            missing.noindex = True
            files["404.html"] = OutputFile("404.html", ctx.render("404.html", missing), kind="page")

        for name, generator in api.generators:
            try:
                for item in generator(site, ctx) or ():
                    files[item.path] = item
            except RynzError as exc:
                self.errors.append(exc)
            except Exception as exc:
                self.errors.append(RynzError(f"{name} failed: {type(exc).__name__}: {exc}"))
        if self.errors:
            raise BuildError(self.errors)

        overlaps = sorted(set(static_files) & set(files))
        merged = {**static_files, **files}
        api.emit("site_built", site, merged)
        written = writer.write(out, merged, cache_dir, self.incremental)
        api.emit("after_write", site, written)
        for message in ctx.notices:
            log.warn(message)
        return BuildResult(site, merged, written, out, time.perf_counter() - start, overlaps)

    # steps ------------------------------------------------------------------
    def _assign_urls(self, pages: list[Page], cfg: Config) -> None:
        self.errors.extend(assign_urls(pages, cfg))
        if self.errors:
            raise BuildError(self.errors)

    def _resolver(self, pages: list[Page], cfg: Config) -> Any:
        by_file = {p.source.name: p.url for p in pages if p.source}
        by_slug = {p.slug: p.url for p in pages}

        def resolve(target: str) -> str | None:
            name = target.rsplit("/", 1)[-1]
            if name in by_file:
                return by_file[name]
            stem = name.rsplit(".", 1)[0]
            return by_slug.get(stem)

        return resolve

    def _render_markdown(self, page: Page, renderer: Renderer, api: PluginAPI, cfg: Config) -> None:
        try:
            result = renderer.render(page.body, page.source)
            page.html = api.pipe("markdown_rendered", result.html, page)
            page.headings = result.headings
            page.images = result.images
            mode = page.toc_mode or loader.toc_mode(cfg.content.toc)
            show = mode == "true" or (mode == "auto" and result.headings >= 4)
            page.toc = result.toc if show else ""
            page.words = word_count(page.body)
            page.reading_time = max(1, math.ceil(page.words / cfg.content.reading_speed))
            if not page.description:
                page.description = page.summary
            if page.data_file:
                page.data = data_mod.read(data_mod.find(cfg.folder("data"), page.data_file))
        except RynzError as exc:
            self.errors.append(exc)
        except Exception as exc:
            self.errors.append(RynzError(f"{type(exc).__name__}: {exc}", page.source))

    def _site(self, cfg: Config, pages: list[Page], hidden: list[Page], renderer: Renderer) -> Site:
        exclude = set(cfg.tags.exclude)
        for page in pages:
            page.sort_by = cfg.content.sort
        posts = collections.sort_posts([p for p in pages if p.is_post], cfg.content.sort)
        collections.link_neighbours(posts)
        collections.link_series(posts)
        collections.link_related(posts, cfg.content.related, exclude)
        others = sorted([p for p in pages if not p.is_post], key=lambda p: p.title.lower())
        try:
            data = data_mod.load_all(cfg.folder("data"))
        except RynzError as exc:
            self.errors.append(exc)
            data = {}
        site = Site(config=cfg, pages=posts + others, posts=posts, tags=collections.tag_index(posts + others, exclude),
                    data=data, drafts=hidden, build_date=self.today)
        meta, body = loader.read_home(cfg)
        home = Page(source=cfg.folder("content") / loader.HOME_FILE, slug="index", type="home",
                    title=str(meta.get("title") or cfg.site.name),
                    description=str(meta.get("description") or cfg.site.description),
                    image=str(meta.get("image") or ""), meta=meta, body=body)
        home.output, home.url, home.permalink = "index.html", "/", cfg.site.url + "/"
        if body:
            on_home = bool(cfg.markdown.anchors and cfg.markdown.anchors_on_home)
            home.html = renderer.render(body, home.source, anchors=on_home).html
        site.home = home
        if self.errors:
            raise BuildError(self.errors)
        return site

    def _partial(self, cfg: Config, renderer: Renderer, name: str) -> str:
        path, text = loader.read_partial(cfg, name)
        return renderer.render(text, path, anchors=False).html if text else ""

    def _globals(self, api: PluginAPI, cfg: Config, manifest: dict[str, str], renderer: Renderer,
                 site: Site) -> dict[str, Any]:
        def asset(name: str) -> str:
            return "/" + manifest.get(name.lstrip("/"), name.lstrip("/"))

        def url_for(slug: str) -> str:
            page = site.page(slug)
            return page.url if page else "/" + slug

        def partial(name: str) -> Any:
            from markupsafe import Markup

            path, text = loader.read_partial(cfg, name)
            return Markup(renderer.render(text, path, anchors=False).html if text else "")

        def has_asset(name: str) -> bool:
            return name.lstrip("/") in manifest

        return {"asset": asset, "has_asset": has_asset, "url_for": url_for, "partial": partial, **api.globals}

    def _template_for(self, page: Page, templates: Templates) -> str:
        if page.template:
            return str(page.template)
        if page.type == "home":
            return "home.html"
        if page.slug == "404" and templates.exists("404.html"):
            return "404.html"
        return f"{page.type}.html"

    def _render_page(self, page: Page, ctx: BuildContext, api: PluginAPI) -> str | None:
        try:
            listing = None
            if page.type == "home":
                cfg = ctx.config
                items = collections.home_posts(ctx.site.posts, cfg.home.limit, cfg.home.pinned_first)
                listing = ListView("home", page.title, page.description, items=items,
                                   groups=collections.by_year(items))
            html = ctx.render(self._template_for(page, ctx.templates), page, listing)
            return str(api.pipe("page_rendered", html, page))
        except RynzError as exc:
            exc.path = exc.path or page.source
            self.errors.append(exc)
        except Exception as exc:
            where = getattr(exc, "filename", None) or page.source
            self.errors.append(RynzError(f"template error: {type(exc).__name__}: {exc}", where,
                                         getattr(exc, "lineno", None)))
        return None


def build(root: Path | str = ".", **options: Any) -> BuildResult:
    return Builder(root, **options).build()


def report(result: BuildResult, show_overlaps: bool = True) -> None:
    site = result.site
    log.ok(f"built {len(site.pages) + 1} pages ({len(site.posts)} posts), {len(result.files)} files "
           f"→ {result.out.name}/ in {result.seconds:.2f}s")
    static = site.config.paths.static
    for path in result.overlaps if show_overlaps else []:
        log.info(f"  {static}/{path} is replaced by the generated {path} (delete the static copy)")
