"""Optional image pipeline (pip install rynz[images]): OG cards, WebP sizes and icons. Needs Pillow."""

from __future__ import annotations

NOTICE = "Pillow is not installed: OG cards and responsive images were skipped (pip install 'rynz[images]')"


def available() -> bool:
    try:
        import PIL  # noqa: F401
    except ImportError:
        return False
    return True
