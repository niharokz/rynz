"""Built-in features. Each module has NAME, enabled(config) and register(api), exactly like a plugin.

Order matters: generators run in this order, so list pages exist before the sitemap and hosting files.
"""

from __future__ import annotations

from types import ModuleType

from rynz.features import (
    archive,
    feed,
    gemini,
    hosting,
    humans_txt,
    indexnow,
    llms,
    og_images,
    opml,
    redirects,
    responsive_images,
    robots,
    security_txt,
    seo,
    sitemap,
    structured_data,
    tags,
)

FEATURES: list[ModuleType] = [
    seo, structured_data, og_images, responsive_images, archive, tags, feed, sitemap, robots, llms, indexnow,
    gemini, security_txt, humans_txt, redirects, hosting, opml,
]
