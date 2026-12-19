---
title: Templates in rynz and the one context every page gets
description: The template context every rynz page receives, the lookup order, the built-in partials, filters and globals, and how to override one template.
toc: true
---

## The context

Every template gets exactly these names:

| Name | Type | What it is |
|---|---|---|
| `page` | Page | The current page; home and list pages get a virtual page with a title, description and URL |
| `site` | Site | `title`, `name`, `url`, `description`, `language`, `author`, `logo`, `posts`, `pages`, `tags`, `data`, `version` |
| `config` | mapping | The merged `rynz.yml` (`config.seo.og_image`); a global, so partials and ejected templates have it too |
| `content` | HTML | The page body |
| `header`, `footer` | HTML | `content/_partials/header.md` and `footer.md` |
| `menu`, `footer_menu` | list | `{title, url, current}` from `navigation` |
| `list` | List or none | On home and list pages: `kind` (home, archive, tags, tag), `title`, `description`, `items`, `groups` (year, posts), `tags` (tag, count, url), `feed` |
| `feeds` | list | `{title, url, type}` for `<link rel="alternate">` |
| `theme` | mapping | The theme's options, plus `name` and `stylesheet` |

## Page fields

`title, description, summary, created, updated, last_updated, tags, type, url, permalink, html, toc, reading_time, words, prev, next, series (name, index, items, prev, next), related, image, og_image, data, extra, draft, pinned`.

## Lookup

1. the page's `template:` field
2. your `templates/` folder
3. the theme's templates (`post.html`, `page.html`, `home.html`, `list.html`, `tag.html`, `404.html`, `base.html`)
4. rynz's built-in partials

## Built-in partials

| Partial | What it outputs |
|---|---|
| `rynz/head.html` | Everything in `<head>`: title, description, canonical, robots, theme colours, icons, Open Graph, Twitter, feeds, stylesheet, JSON-LD |
| `rynz/meta.html` | One line under a title: dates (labels from `dates.updated_label` / `published_label`), reading time, tags, a draft marker |
| `rynz/toc.html` | The table of contents in `<details>` |
| `rynz/prevnext.html` | Older and newer posts |
| `rynz/related.html` | Related posts |
| `rynz/series.html` | The posts of a series |
| `rynz/tags.html` | Tag links |
| `rynz/search.html` | A no-JavaScript search form for a search engine, limited to your site |

## Filters and globals

Filters: `date` (uses `dates.format`), `iso`, `rfc822`, `rfc3339`, `ago` ("3 weeks ago", at build time), `absolute_url`, `words`, `truncate_words`, `jsonld`.

Globals: `asset('nss.css')` (the fingerprinted URL), `has_asset(name)`, `url_for(slug)`, `partial(name)`, `page_title(page, site)`, `social_image(page, site)`, `structured_data(page, site)`.

## Overriding a template

```bash
rynz theme eject post.html
rynz theme eject rynz/meta.html
```

copies the file into `templates/`, where it takes priority. Keep the output class-free; `rynz check` will tell you if not.
