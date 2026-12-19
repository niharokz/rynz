---
title: SEO in rynz — head tags, titles and JSON-LD
description: What rynz/head.html outputs, how page titles are built, which social image a page gets, and the JSON-LD graph rynz adds to every page type.
---

## The head partial

`{% include "rynz/head.html" %}` outputs charset and viewport, the title, description, author, canonical (or `noindex`), color-scheme and theme colours, icons that exist in `static/`, Open Graph, Twitter card, `article:published_time`, `modified_time` and tags for posts, feed links, the fingerprinted stylesheet, JSON-LD, and any `head:` from frontmatter.

## Titles

```yaml
seo:
  title_template: "{title} · {site.title}"
```

The home page always uses `site.name`. List pages take their titles from `archive.title`, `tags.title` and `tags.tag_title`, so nothing is hard-coded in templates.

## Social images

In order: the page's `image:`, its generated card (`og_image: auto`), a path in `seo.og_image`, `seo.default_image`, then `site.logo`.

## JSON-LD

| Page | Graph |
|---|---|
| Home | WebSite + Person (from `site.author`, including `job_title` and `same_as`) |
| Post | BlogPosting (headline, dates, keywords, word count, image) + BreadcrumbList |
| Page | WebPage + BreadcrumbList |
| Archive, tags | CollectionPage + BreadcrumbList |

It is a `<script type="application/ld+json">` block: data, never executed. Turn it off with `seo.structured_data: false`.
