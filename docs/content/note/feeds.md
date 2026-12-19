---
title: RSS, Atom and JSON feeds from a rynz site
description: How rynz writes RSS with full content and an XSL stylesheet, plus Atom, JSON Feed and one feed per tag, and which posts each feed includes.
---

```yaml
feeds:
  rss:  { enabled: true, output: rss.xml, limit: 20, full_content: true, stylesheet: true }
  atom: true
  json: true
  per_tag: true
```

- **RSS 2.0** with `content:encoded` (the full post, links made absolute, heading anchors removed), categories from tags, the site logo as channel image, and `lastBuildDate` from the newest post, so the feed only changes when content does.
- **XSL stylesheet**: opening `rss.xml` in a browser shows a readable page instead of raw XML. It is a stylesheet, not a script.
- **Atom** and **JSON Feed 1.1** with the same posts.
- **Per-tag feeds** at `tags/<tag>.xml`, linked from each tag page and its `<head>`.

Feeds include posts only, newest first, skipping `nofeed: true` and `noindex: true`.
