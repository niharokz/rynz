---
title: The rynz plugin API with a complete example plugin
description: How to write a rynz plugin — hooks, generators, check rules, filters and globals — with a complete, working example and how to load it.
toc: true
---

A plugin is a Python module with a `register(api)` function. rynz's own features use exactly this API.

## Loading

```yaml
plugins:
  - plugins/stamp.py        # a file in the site
  - rynz_webmentions        # an installed module
```

Packages can also register an entry point in the `rynz.plugins` group; they load automatically.

## Hooks

| Hook | Arguments | Returns |
|---|---|---|
| `config_loaded` | `config` | — |
| `page_loaded` | `page, config` | — |
| `markdown_rendered` | `page, html` | new HTML (or None to keep it) |
| `page_rendered` | `page, html` | new HTML (or None) |
| `site_built` | `site, files` | — |
| `after_write` | `site, written_paths` | — |

## Generators, rules, filters, globals

- `@api.generator` → `fn(site, ctx)` yields `OutputFile(path, content)`. `ctx.render(template, page, listing)` renders with the full template context; `ctx.virtual(path, title)` makes a page; `ctx.listed` adds it to the sitemap.
- `@api.check_rule("my.rule", "warning")` → `fn(facts, ctx)` yields `Issue(rule, message, file, line)`.
- `@api.filter("name")` and `@api.template_global("name")` add to every template.

## A complete example

`plugins/now_badge.py` adds a "recently updated" badge to pages changed in the last 30 days, writes `/stats.json`, and warns about posts without tags:

```python
"""Badges for fresh pages, a stats file, and a check for untagged posts."""

import datetime as dt
import json

from rynz.plugins import Issue, OutputFile

REQUIRES_API = 1


def register(api):
    today = dt.date.today()

    @api.hook("page_rendered")
    def badge(page, html):
        if page.last_updated and (today - page.last_updated).days <= 30:
            return html.replace("</h1>", " <small>fresh</small></h1>", 1)
        return None

    @api.generator
    def stats(site, ctx):
        data = {"posts": len(site.posts), "pages": len(site.pages), "tags": sorted(site.tags)}
        yield OutputFile("stats.json", json.dumps(data, indent=1))

    @api.check_rule("content.untagged", "warning")
    def untagged(facts, ctx):
        page = next((p for p in ctx.content if p.output == facts.rel), None)
        if page is not None and page.is_post and not page.tags:
            yield Issue("content.untagged", "post has no tags", facts.rel)
```

Hook names from 2.0 (`html`, `site`, `done`…) are rejected with a message naming the new hook.
