"""The Jinja environment: template lookup order, filters and globals."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import jinja2
from markupsafe import Markup

from rynz.config import Config
from rynz.errors import RynzError
from rynz.render import filters
from rynz.render.theme import Theme

BUILTIN_TEMPLATES = Path(__file__).resolve().parent.parent / "templates"


def _jsonld(value: Any) -> Markup:
    """JSON for a <script type="application/ld+json"> block, safe against </script> injection."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)
    return Markup(text.replace("</", "<\\/"))


class Templates:
    """Lookup: site templates/ → theme templates → rynz built-ins (rynz/…)."""

    def __init__(self, cfg: Config, theme: Theme, extra_filters: dict[str, Callable[..., Any]],
                 extra_globals: dict[str, Any], today: Any):
        self.dirs = [d for d in (cfg.folder("templates"), theme.templates, BUILTIN_TEMPLATES) if d.is_dir()]
        self.env = jinja2.Environment(
            loader=jinja2.FileSystemLoader([str(d) for d in self.dirs]),
            autoescape=jinja2.select_autoescape(["html", "xml", "xsl"]),
            trim_blocks=True,
            lstrip_blocks=True,
            undefined=jinja2.ChainableUndefined,
            keep_trailing_newline=True,
        )
        fmt = str(cfg.dates.format)

        def date_filter(value: Any, f: str | None = None) -> str:
            return filters.date(value, f or fmt)

        self.env.filters.update({
            "date": date_filter,
            "iso": filters.iso,
            "rfc822": filters.rfc822,
            "rfc3339": filters.rfc3339,
            "ago": lambda v: filters.ago(v, today),
            "words": filters.words,
            "truncate_words": filters.truncate_words,
            "absolute_url": lambda p: cfg.site.url + ("/" + str(p).lstrip("/") if str(p) not in ("", "/") else "/")
            if not str(p).startswith(("http://", "https://")) else str(p),
            "absolutize": lambda h: Markup(filters.absolutize(str(h), cfg.site.url)),
            "jsonld": _jsonld,
            "cdata": lambda h: Markup(str(h).replace("]]>", "]]]]><![CDATA[>")),
            **extra_filters,
        })
        self.env.globals["config"] = cfg  # every template, ejected or built-in, can read the site config
        self.env.globals.update(extra_globals)

    def exists(self, name: str) -> bool:
        try:
            self.env.get_template(name)
            return True
        except jinja2.TemplateNotFound:
            return False

    def render(self, name: str, **context: Any) -> str:
        try:
            return self.env.get_template(name).render(**context)
        except jinja2.TemplateNotFound as exc:
            raise RynzError(f"template `{exc.name}` not found in "
                            + ", ".join(str(d) for d in self.dirs[:2])) from exc
        except jinja2.TemplateSyntaxError as exc:
            raise RynzError(f"template syntax error: {exc.message}", exc.filename or name, exc.lineno) from exc

    def files(self) -> list[Path]:
        return [p for d in self.dirs for p in d.rglob("*") if p.is_file()]
