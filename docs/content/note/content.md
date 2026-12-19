---
title: Content in rynz — notes, posts, pages and frontmatter
description: How rynz finds Markdown notes, decides posts from pages, builds URLs, fills dates from git, and every frontmatter field a note can use.
toc: true
---

## Notes, posts and pages

Every `*.md` under `content/` is a note, unless a folder or file name starts with `_` or `.`. By convention notes live in `content/note/`.

- `type: post` makes a **post**: dated, in feeds, in the archive and on the home page.
- Anything else is a **page** (about, now, uses, links). Change the default with `content.default_type`.

`content/_index.md` is the home page text. `content/_partials/` holds `header.md`, `footer.md` and any partial a template asks for with `partial('name')`.

## URLs

The URL comes from the file name (or `slug:`), never the folder: `content/note/vim.md` is `/vim`. `content.urls` picks the style:

| Style | File | Link |
|---|---|---|
| `clean` (default) | `vim.html` | `/vim` |
| `pretty` | `vim/index.html` | `/vim/` |
| `flat` | `vim.html` | `/vim.html` |

`content.permalink` can add `{year}`, `{month}` or `{folder}`. A note called `404.md` always writes `404.html`.

## Dates

With `dates.source: git` (the default), `created` is the date of a file's first commit and `updated` of its last. Files you haven't committed use their modification time. Dates in frontmatter always win. In CI, clone the full history (`GIT_DEPTH: 0`); rynz warns about shallow clones.

## Frontmatter

| Field | Meaning |
|---|---|
| `title` | Required. Aim for 30–60 characters |
| `description` | Meta description, feeds, cards. Aim for 120–160. Falls back to `summary` |
| `type` | `post` or `page` |
| `created` (or `date`), `updated` | Override git dates |
| `tags` | A list |
| `draft` | Only built with `--drafts` and by `rynz serve` (marked "draft") |
| `slug` | URL path instead of the file name |
| `aliases` | Old URLs that redirect here |
| `toc` | `true`, `false` or `auto` (shown with 4 or more headings); the site default is `content.toc` (default `auto`) |
| `pinned` | Show first on the home page |
| `series` | Series name; posts in it get a list and their own order |
| `summary` | Plain-text summary; default is the first paragraph |
| `image` | Social image for this page |
| `noindex`, `nofeed` | Keep out of search engines / feeds |
| `template` | Render with this template |
| `data` | A file in `data/`, available as `page.data` |
| `stale_after` | Days until `rynz check` calls the page stale |
| `head` | Raw HTML added to `<head>` |

Any other field is kept in `page.extra`.

Lists (home, archive, tags) sort and group by the date `content.sort` names, so each post sits under the year of the date shown next to it.

## Data-driven pages

```yaml
---
title: Projects I build and run
data: projects.yml
---
```

`page.data` holds the parsed file. The nss theme lists items with `title`, `url` and `description`; your own template can do anything. All data files are also in `site.data`, and `home.sections` shows them as cards on the home page.
