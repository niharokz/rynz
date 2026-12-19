---
title: Markdown in rynz and class-free syntax highlighting
description: What rynz adds to Markdown — class-free code highlighting, heading anchors, callouts, figures, image sizes and link rewriting — and how each is written.
toc: true
---

rynz uses markdown2 with tables, footnotes, fenced code, task lists and strikethrough on, then post-processes the HTML. Nothing it produces has a `class` or a `style=`.

## Code highlighting

Fenced code is highlighted with plain elements, so the theme colours it with element selectors and it still reads well in a feed reader without any CSS:

| Token | Element |
|---|---|
| keyword | `<b>` |
| comment | `<i>` |
| string | `<samp>` |
| number, constant | `<var>` |
| function, class name | `<strong>` |
| builtin, type, attribute | `<em>` |
| diff added / removed | `<ins>` / `<del>` |

Languages: Python, Bash (sh, shell, console), YAML, JSON, HTML (XML, SVG), CSS, Go, SQL and diff. Other languages are shown plain. The block keeps its language as `data-lang`:

```html
<pre><code data-lang="python"><b>def</b> <strong>add</strong>(a, b):
    <b>return</b> a + b  <i># sum</i></code></pre>
```

## Callouts

```markdown
> [!WARNING]
> Back up first.
```

becomes `<aside><strong>Warning</strong><p>Back up first.</p></aside>`. Any word works; NOTE, TIP, IMPORTANT, WARNING, CAUTION, INFO and DANGER get nice titles.

## Figures

An image with a title becomes a figure:

```markdown
![A rack of servers](/img/rack.webp "My homelab in 2026")
```

## Images

Local images get `width` and `height` from the file (PNG, JPEG, GIF, WebP, SVG), `decoding="async"`, and `loading="lazy"` from the second image on. With `rynz[images]`, PNG and JPEG images also get WebP sizes in a `<picture>`.

## Links

- `[x](other-note.md)` and `[x](/other.html)` become the note's real URL.
- Absolute links to your own site become relative.
- External links get `rel="noopener"` (`markdown.external_links`).

## Headings

`h2`–`h4` get an id and a `#` link inside them. The links are never added in `_partials/`, and on the home page (`_index.md`) only with `markdown.anchors_on_home: true`. With `toc: true` (or `auto` and four headings), the theme shows a table of contents in a `<details>`.
