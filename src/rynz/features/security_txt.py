"""/.well-known/security.txt (RFC 9116). Expires is recomputed on every build."""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "security_txt"


def enabled(config: Config) -> bool:
    return bool(config.security_txt.enabled)


def register(api: PluginAPI) -> None:
    @api.generator
    def security(site: Any, ctx: Any) -> Iterator[OutputFile]:
        cfg = site.config.security_txt
        expires = dt.datetime.combine(site.build_date + dt.timedelta(days=int(cfg.expires_days)), dt.time(),
                                      tzinfo=dt.timezone.utc)
        text = ctx.templates.render("rynz/security.txt", site=site, cfg=cfg,
                                    expires=expires.isoformat().replace("+00:00", "Z"))
        yield OutputFile(".well-known/security.txt", text)
