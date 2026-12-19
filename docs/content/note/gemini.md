---
title: A Gemini capsule from your rynz posts
description: How rynz turns your posts into a Gemini capsule with an index, a log and one gemtext file per post, and how to write the capsule's header.
---

```yaml
gemini:
  enabled: true
  output: gem
  header: _partials/gemini-header.gmi
```

The build writes `gem/index.gmi` (your header, then a dated log of posts) and `gem/log/<slug>.gmi` for each post. Serve the `gem/` folder with any Gemini server.

Markdown becomes gemtext: headings (up to `###`), lists, quotes and code blocks are kept; links move to their own `=>` lines after the paragraph; tables become plain lines; emphasis is dropped.

`content/_partials/gemini-header.gmi` is plain gemtext:

```text
# my capsule

Notes about Linux and the things I build.
```
