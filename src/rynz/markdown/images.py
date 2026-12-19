"""Image post-processing: width/height read from the file header (no Pillow needed), lazy loading after the first."""

from __future__ import annotations

import re
import struct
from pathlib import Path

from rynz.markdown.html_utils import outside_pre, parse_attrs, render_attrs

IMG_RE = re.compile(r"<img\b([^>]*?)\s*/?>")


def image_size(path: Path) -> tuple[int, int] | None:
    """(width, height) of a PNG, GIF, JPEG, WebP or SVG with width/height, or None."""
    try:
        with path.open("rb") as f:
            head = f.read(64 * 1024)
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 24:
        return struct.unpack(">II", head[16:24])
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", head[6:10])
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        chunk = head[12:16]
        if chunk == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if chunk == b"VP8L":
            bits = int.from_bytes(head[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if head[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(head):
            if head[i] != 0xFF:
                i += 1
                continue
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", head[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", head[i + 2:i + 4])[0]
    if path.suffix.lower() == ".svg":
        text = head.decode("utf-8", "ignore")
        sw = re.search(r'<svg[^>]*\bwidth="(\d+(?:\.\d+)?)(?:px)?"', text)
        sh = re.search(r'<svg[^>]*\bheight="(\d+(?:\.\d+)?)(?:px)?"', text)
        if sw and sh:
            return int(float(sw.group(1))), int(float(sh.group(1)))
    return None


def local_file(src: str, static_dirs: list[Path], page_dir: Path | None) -> Path | None:
    """The file behind a local image src, or None for remote/data URLs."""
    if not src or src.startswith(("http://", "https://", "//", "data:")):
        return None
    clean = src.split("?")[0].split("#")[0]
    candidates = [d / clean.lstrip("/") for d in static_dirs]
    if page_dir and not clean.startswith("/"):
        candidates.insert(0, page_dir / clean)
    return next((c for c in candidates if c.is_file()), None)


def process(text: str, static_dirs: list[Path], page_dir: Path | None) -> tuple[str, list[str]]:
    """Add width/height and loading="lazy" (not on the first image). Returns (html, local image srcs)."""
    seen: list[str] = []
    count = [0]

    def repl(match: re.Match[str]) -> str:
        attrs = parse_attrs(match.group(1))
        src = attrs.get("src", "")
        attrs.setdefault("alt", "")
        path = local_file(src, static_dirs, page_dir)
        if path is not None:
            seen.append(src)
            size = image_size(path)
            if size and "width" not in attrs and "height" not in attrs:
                attrs["width"], attrs["height"] = str(size[0]), str(size[1])
        if count[0] > 0:
            attrs.setdefault("loading", "lazy")
        count[0] += 1
        attrs.setdefault("decoding", "async")
        return f"<img{render_attrs(attrs)}>"

    return outside_pre(text, lambda part: IMG_RE.sub(repl, part)), seen
