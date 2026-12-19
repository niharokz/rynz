---
title: sitemap, robots.txt, llms.txt and other site files
description: The site files rynz writes — sitemap.xml, robots.txt with an AI crawler policy, llms.txt, security.txt, humans.txt and an OPML blogroll.
---

## sitemap.xml

Every indexable page, archive and tag page with `lastmod` from its updated date, plus `<image:image>` entries for local images. `noindex` pages and drafts are left out.

## robots.txt and AI crawlers

```yaml
robots:
  ai: search-only     # allow | search-only | block
```

- `allow`: everyone may crawl.
- `search-only`: search and answer agents (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User, DuckAssistBot) are allowed; training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot, Applebot-Extended, Meta-ExternalAgent, Amazonbot, Bytespider, cohere-ai) are blocked.
- `block`: all of them are blocked.

With `robots.list_ai: true` and `ai: allow`, every known crawler is also named with `Allow: /`. With the sitemap on, `robots.txt` ends with its `Sitemap:` line; `robots.extra` adds your own lines.

The lists live in a data file inside rynz, so they are updated without code changes.

## llms.txt

```yaml
llms:
  enabled: true
  about: [about, now, uses]
  note: Content is CC BY 4.0.
```

`/llms.txt` lists the site, the pages in `about` and every post with its description; `/llms-full.txt` has every post's Markdown, newest first.

## security.txt, humans.txt, OPML

```yaml
security_txt: { enabled: true, contact: "mailto:you@example.com" }
humans_txt: true
opml: true        # needs data/blogroll.yml: [{title, url, feed}]
```

`security.txt`'s `Expires` is set `expires_days` after each build, so it never lapses while you keep building. If a file with the same name is in `static/`, the generated one wins and the build tells you to delete the static copy.
