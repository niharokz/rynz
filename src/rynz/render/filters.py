"""Template filters: dates, URLs and text helpers."""

from __future__ import annotations

import datetime as dt
import email.utils
import re
from typing import Any


def to_date(value: Any) -> dt.date | dt.datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, (dt.date, dt.datetime)):
        return value
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def date(value: Any, fmt: str = "%d %b %Y") -> str:
    d = to_date(value)
    return d.strftime(fmt) if d else ""


def iso(value: Any) -> str:
    d = to_date(value)
    return d.isoformat() if d else ""


def rfc822(value: Any) -> str:
    d = to_date(value)
    if d is None:
        return ""
    if not isinstance(d, dt.datetime):
        d = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
    return email.utils.format_datetime(d)


def rfc3339(value: Any) -> str:
    d = to_date(value)
    if d is None:
        return ""
    if not isinstance(d, dt.datetime):
        d = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
    return d.isoformat().replace("+00:00", "Z")


def ago(value: Any, today: dt.date) -> str:
    """'today', '3 days ago', '2 months ago' — computed at build time."""
    d = to_date(value)
    if d is None:
        return ""
    if isinstance(d, dt.datetime):
        d = d.date()
    days = (today - d).days
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    for size, unit in ((365, "year"), (30, "month"), (7, "week"), (1, "day")):
        if days >= size:
            n = days // size
            return f"{n} {unit}{'s' if n != 1 else ''} ago"
    return "today"


def words(text: str) -> int:
    return len(re.sub(r"<[^>]+>", " ", str(text)).split())


def truncate_words(text: str, count: int = 30) -> str:
    parts = re.sub(r"<[^>]+>", " ", str(text)).split()
    return " ".join(parts[:count]) + ("…" if len(parts) > count else "")


ANCHOR_RE = re.compile(r' <a href="#[^"]*" aria-label="Link to this section">#</a>')


def absolutize(html: str, base: str) -> str:
    """For feeds, which readers show outside the site: absolute href/src, no heading anchor links."""
    base = base.rstrip("/")
    html = ANCHOR_RE.sub("", html)

    def srcset(match: re.Match[str]) -> str:
        parts = [p.strip() for p in match.group(1).split(",")]
        fixed = [base + p if p.startswith("/") and not p.startswith("//") else p for p in parts]
        return f'srcset="{", ".join(fixed)}"'

    html = re.sub(r'srcset="([^"]*)"', srcset, html)
    return re.sub(r'(\s(?:href|src)=")/(?!/)', rf"\1{base}/", html)
