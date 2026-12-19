"""Draw the rynz logo set (option A, "grid r") into assets/logo/. Run: python scripts/make_logo.py

The mark is an "r" of filled squares on a 4×4 grid, echoing the nss grid background.
The wordmark uses the same squares, so no font is needed anywhere.
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TEAL = "#3a807a"
INK = "#66bdb3"
DARK = "#070b0f"
OUT = Path(__file__).resolve().parent.parent / "assets" / "logo"

MARK = {(0, 0), (1, 0), (2, 0), (3, 1), (0, 1), (0, 2), (0, 3)}  # (col, row) filled cells
LETTERS = {  # 3 columns × 4 rows (row 3 is the descender)
    "r": {(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)},
    "y": {(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (2, 2), (0, 3), (1, 3)},
    "n": {(0, 0), (1, 0), (0, 1), (2, 1), (0, 2), (2, 2)},
    "z": {(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)},
}


def rect(x: float, y: float, size: float, rx: float, fill: str, extra: str = "") -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{rx:g}" fill="{fill}"{extra}/>'


def mark_svg(ghost: bool = True, background: str = "") -> str:
    cell, gap, pad = 24, 6, 3
    parts = [f'<rect width="120" height="120" rx="22" fill="{background}"/>'] if background else []
    for row in range(4):
        for col in range(4):
            x, y = pad + col * (cell + gap), pad + row * (cell + gap)
            if (col, row) in MARK:
                parts.append(rect(x, y, cell, 4, TEAL if not background else INK))
            elif ghost:
                parts.append(rect(x + .5, y + .5, cell - 1, 4, "none",
                                  f' stroke="{TEAL}" stroke-opacity=".35"'))
    return "\n  ".join(parts)


def wordmark(x0: float, y0: float, cell: float = 14, gap: float = 4) -> str:
    parts = []
    for i, letter in enumerate("rynz"):
        left = x0 + i * (3 * cell + 2 * gap + cell + gap)
        for col, row in LETTERS[letter]:
            parts.append(rect(left + col * (cell + gap), y0 + row * (cell + gap), cell, 2.5, TEAL))
    return "\n  ".join(parts)


def svg(width: int, height: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">\n  <title>{title}</title>\n  '
            f"{body}\n</svg>\n")


def draw_mark(size: int, background: str = "") -> Image.Image:
    scale = size / 120
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if background:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=22 * scale, fill=background)
    inset = 14 * scale if background else 0
    inner = (size - 2 * inset) / 120
    for col, row in MARK:
        x, y = inset + (3 + col * 30) * inner, inset + (3 + row * 30) * inner
        d.rounded_rectangle([x, y, x + 24 * inner, y + 24 * inner], radius=max(1, 4 * inner),
                            fill=INK if background else TEAL)
    return img


def social_card() -> bytes:
    img = Image.new("RGB", (1200, 630), DARK)
    d = ImageDraw.Draw(img)
    for x in range(0, 1200, 48):
        d.line([(x, 0), (x, 630)], fill="#0f2224")
    for y in range(0, 630, 48):
        d.line([(0, y), (1200, y)], fill="#0f2224")
    mark = draw_mark(240)
    img.paste(mark, (120, 150), mark)
    cell, gap = 26, 8
    for i, letter in enumerate("rynz"):
        left = 430 + i * (4 * cell + 3 * gap)
        for col, row in LETTERS[letter]:
            x, y = left + col * (cell + gap), 190 + row * (cell + gap)
            d.rounded_rectangle([x, y, x + cell, y + cell], radius=4, fill=TEAL)
    font = ImageFont.load_default(size=38)
    d.text((430, 360), "Markdown in, class-free HTML out.", font=font, fill="#e6ecec")
    d.text((430, 412), "No JavaScript. No tracking.", font=font, fill="#8b979a")
    d.text((430, 500), "rynz.de", font=ImageFont.load_default(size=30), fill=INK)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "logo-mark.svg").write_text(svg(120, 120, mark_svg(), "rynz"), encoding="utf-8")
    (OUT / "icon.svg").write_text(svg(120, 120, mark_svg(ghost=False, background=DARK), "rynz"),
                                  encoding="utf-8")
    body = mark_svg() + "\n  " + wordmark(150, 33)
    (OUT / "logo.svg").write_text(svg(440, 120, body, "rynz"), encoding="utf-8")
    icon = draw_mark(512, DARK)
    icon.resize((192, 192), Image.LANCZOS).save(OUT / "icon-192.png")
    icon.save(OUT / "icon-512.png")
    icon.resize((180, 180), Image.LANCZOS).save(OUT / "apple-touch-icon.png")
    icon.save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    draw_mark(512).save(OUT / "logo-mark.png")
    (OUT / "og-card.png").write_bytes(social_card())
    print(f"wrote {len(list(OUT.iterdir()))} files to {OUT}")


if __name__ == "__main__":
    main()
