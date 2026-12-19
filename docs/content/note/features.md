---
title: Everything rynz builds in, from feeds to Gemini
description: The features built into rynz — feeds, SEO, images, site files, IndexNow, Gemini and host files — with the config switch that turns each one on.
---

Each feature is a module that uses the same [plugin API](/plugins) as your own plugins. `rynz plugins list` shows which are on.

| Feature | Default | Switch | Docs |
|---|---|---|---|
| Archive and tag pages | on | `archive`, `tags` | [content](/content) |
| RSS (Atom, JSON Feed, per tag) | RSS on | `feeds` | [feeds](/feeds) |
| SEO head and JSON-LD | on | `seo` | [SEO](/seo) |
| OG cards, WebP sizes, icons | off / on | `seo.og_image: auto`, `images` | [images](/images) |
| sitemap.xml | on | `sitemap` | [site files](/site-files) |
| robots.txt with an AI policy | on | `robots.ai` | [site files](/site-files) |
| llms.txt and llms-full.txt | off | `llms` | [site files](/site-files) |
| security.txt, humans.txt, OPML | off | `security_txt`, `humans_txt`, `opml` | [site files](/site-files) |
| IndexNow and `rynz ping` | off | `indexnow` | [IndexNow](/indexnow) |
| Gemini capsule | off | `gemini` | [Gemini](/gemini) |
| `_redirects`, `_headers`, redirect pages | by host | `hosting.target`, `redirects` | [deploying](/deploying) |
| Fingerprinted CSS | on | `assets.fingerprint` | [themes](/themes) |
