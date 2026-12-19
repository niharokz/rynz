"""Favicon set from the site logo: favicon.ico (16/32/48), icon-192.png, icon-512.png, apple-touch-icon.png."""

from __future__ import annotations

import io
from pathlib import Path


def make(logo: Path, background: str = "") -> dict[str, bytes]:
    """{file name: bytes}. A transparent logo gets `background` behind it for the apple icon."""
    from PIL import Image

    src = Image.open(logo).convert("RGBA")
    side = max(src.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(src, ((side - src.width) // 2, (side - src.height) // 2), src)

    def png(size: int, bg: str = "") -> bytes:
        img = square.resize((size, size), Image.LANCZOS)
        if bg:
            base = Image.new("RGBA", img.size, bg)
            base.alpha_composite(img)
            img = base
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return buf.getvalue()

    ico = io.BytesIO()
    square.save(ico, "ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    return {
        "favicon.ico": ico.getvalue(),
        "icon-192.png": png(192),
        "icon-512.png": png(512),
        "apple-touch-icon.png": png(180, background or "#070b0f"),
    }
