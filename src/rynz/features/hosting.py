"""Host files: _redirects (GitLab Pages, Cloudflare Pages, Netlify) and _headers (Cloudflare Pages, Netlify).

_headers gives fingerprinted CSS a one-year immutable cache and adds security headers. GitLab Pages
ignores _headers, so it is not written there.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.features.redirects import pairs
from rynz.plugins.api import PluginAPI

NAME = "hosting"
HEADER_HOSTS = ("cloudflare-pages", "netlify")


def enabled(config: Config) -> bool:
    return config.hosting.target != "none"


def register(api: PluginAPI) -> None:
    @api.generator
    def host_files(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config
        if cfg.redirects.enabled:
            rules = [(alias, page.url) for alias, page in pairs(site)]
            if rules:
                yield OutputFile("_redirects", ctx.templates.render("rynz/_redirects", rules=rules))
        if cfg.hosting.target in HEADER_HOSTS:
            hashed = sorted(path for name, path in ctx.manifest.items() if path != name)
            yield OutputFile("_headers", ctx.templates.render("rynz/_headers", hashed=hashed, csp=cfg.hosting.csp))
