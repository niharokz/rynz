---
title: Hello, world — my first post with rynz
description: How this site is built, written in Markdown and turned into plain HTML with no classes, no JavaScript and no tracking.
type: post
tags: [meta, rynz]
---

This is a post. Every `.md` file in `content/note/` is a note: add `type: post` to make it a
post (dated, in the feed, the archive and on the home page). Anything else is a page.

## Writing

Use plain Markdown. Code is highlighted without classes:

```python
def greet(name: str) -> str:
    return f"Hello, {name}"  # plain elements, coloured by the theme
```

> [!TIP]
> Run `rynz add post "A new idea"` to start a draft with all the frontmatter fields.

## Next steps

Edit `rynz.yml`, write a post, and run `rynz serve` to preview it.
