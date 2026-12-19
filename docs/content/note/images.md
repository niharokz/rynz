---
title: Social cards, WebP sizes and icons with rynz[images]
description: What pip install rynz[images] adds — a 1200×630 social card per page, responsive WebP copies in picture elements, and a favicon set made from your logo.
---

```bash
pip install "rynz[images]"
```

This adds Pillow. Without it, these features are skipped with one notice and the rest of the build is unchanged.

## Social cards

```yaml
seo:
  og_image: auto
```

Every page without its own `image:` gets a 1200×630 card at `/og/<slug>.png`: the title on the theme's dark grid, the site name, the host and your logo (PNG, JPEG or WebP). Cards are cached in `.rynz/og/`. For non-Latin titles, set `images.og_font` to a TTF or OTF file.

## Responsive images

Local PNG and JPEG images become a `<picture>` with WebP copies at `images.sizes` widths smaller than the original. `images.max_kb` sets the size `rynz check` warns about.

## Icons

```bash
rynz images --icons
```

writes `favicon.ico`, `icon-192.png`, `icon-512.png` and `apple-touch-icon.png` into `static/` from `site.logo`. The head partial links whichever exist.
