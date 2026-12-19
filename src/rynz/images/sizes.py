"""Responsive WebP copies of local images, cached in .rynz/images/."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

RASTER = (".png", ".jpg", ".jpeg")


def widths_for(original: int, sizes: list[int]) -> list[int]:
    """Configured widths smaller than the original, plus the original width."""
    return sorted({w for w in sizes if w < original} | {original})


def webp(source: Path, width: int, cache_dir: Path) -> bytes:
    """WebP bytes of source scaled to width (cached by file content and width)."""
    from PIL import Image

    data = source.read_bytes()
    key = hashlib.sha256(data + str(width).encode()).hexdigest()[:20]
    cached = cache_dir / f"{key}.webp"
    if cached.is_file():
        return cached.read_bytes()
    img = Image.open(io.BytesIO(data))
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=80, method=4)
    out = buf.getvalue()
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(out)
    return out


def variant_path(src: str, width: int) -> str:
    """/img/photo.png → /img/photo-480.webp"""
    stem, _, _ = src.rpartition(".")
    return f"{stem}-{width}.webp"
