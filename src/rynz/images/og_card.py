"""Draw a 1200×630 social card: grid background, title, site name and logo, in the theme's colours."""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any

WIDTH, HEIGHT = 1200, 630


@dataclass(frozen=True)
class Colors:
    bg: str = "#070b0f"
    fg: str = "#e6ecec"
    muted: str = "#8b979a"
    accent: str = "#3a807a"
    ink: str = "#66bdb3"


def _rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _font(path: str, size: int) -> Any:
    from PIL import ImageFont

    if path:
        return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow without scalable default font
        return ImageFont.load_default()


def _wrap(draw: Any, text: str, font: Any, width: int, max_lines: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and draw.textlength(lines[-1] + "…", font=font) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def draw(title: str, site_name: str, site_url: str, logo: Path | None = None, colors: Colors | None = None,
         font_path: str = "") -> bytes:
    """PNG bytes of the card."""
    from PIL import Image, ImageDraw

    c = colors or Colors()
    img = Image.new("RGB", (WIDTH, HEIGHT), _rgb(c.bg))
    d = ImageDraw.Draw(img)
    grid = tuple(int(a * 0.82 + b * 0.18) for a, b in zip(_rgb(c.bg), _rgb(c.accent), strict=False))
    for x in range(0, WIDTH, 48):
        d.line([(x, 0), (x, HEIGHT)], fill=grid, width=1)
    for y in range(0, HEIGHT, 48):
        d.line([(0, y), (WIDTH, y)], fill=grid, width=1)
    d.rectangle([0, 0, 14, HEIGHT], fill=_rgb(c.accent))
    left = 96
    top = 96
    if logo is not None and logo.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        try:
            mark = Image.open(logo).convert("RGBA")
            mark.thumbnail((96, 96))
            img.paste(mark, (left, top), mark)
            top += 120
        except OSError:
            pass
    title_font = _font(font_path, 68)
    lines = _wrap(d, title, title_font, WIDTH - left * 2, 4)
    y = max(top, (HEIGHT - len(lines) * 84) // 2 - 20)
    for line in lines:
        d.text((left, y), line, font=title_font, fill=_rgb(c.fg))
        y += 84
    small = _font(font_path, 30)
    d.text((left, HEIGHT - 110), site_name, font=small, fill=_rgb(c.ink))
    host = site_url.split("://", 1)[-1]
    d.text((WIDTH - left - d.textlength(host, font=small), HEIGHT - 110), host, font=small, fill=_rgb(c.muted))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()
