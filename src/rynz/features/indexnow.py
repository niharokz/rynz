"""IndexNow: write /<key>.txt at build time; `rynz ping` submits changed URLs (see rynz.cli.ping)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Iterator
from typing import Any

from rynz.build.outputs import OutputFile
from rynz.config import Config
from rynz.plugins.api import PluginAPI

NAME = "indexnow"


def enabled(config: Config) -> bool:
    return bool(config.indexnow.enabled and config.indexnow.key)


def submit(config: Config, urls: list[str], timeout: int = 30) -> tuple[bool, str]:
    """POST urls to IndexNow. Never raises: returns (ok, message)."""
    host = config.site.url.split("://", 1)[-1].split("/", 1)[0]
    key = config.indexnow.key
    body = json.dumps({"host": host, "key": key, "keyLocation": f"{config.site.url}/{key}.txt",
                       "urlList": urls}).encode()
    req = urllib.request.Request(str(config.indexnow.endpoint), data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return True, f"sent {len(urls)} URLs, HTTP {res.status}"
    except urllib.error.HTTPError as exc:
        return False, f"IndexNow answered HTTP {exc.code}: {exc.reason}"
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        return False, f"could not reach IndexNow: {exc}"


def register(api: PluginAPI) -> None:
    @api.generator
    def key_file(site: Any, ctx: Any) -> Iterator[OutputFile]:
        key = site.config.indexnow.key
        yield OutputFile(f"{key}.txt", key)
