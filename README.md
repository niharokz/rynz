<p align="center"><img src="https://gitlab.com/niharokz/rynz/-/raw/master/assets/logo/logo.svg" alt="rynz" width="300"></p>

# rynz

**rynz turns a folder of Markdown files into a plain, fast website: class-free HTML, no JavaScript, no tracking.**

It builds [nih.ar](https://nih.ar) and its own site, [rynz.de](https://rynz.de). Everything a personal site needs (feeds, sitemap, SEO tags, JSON-LD, social cards, `llms.txt`, IndexNow, a Gemini capsule, `security.txt`) is built in and switched on in one config file, so your site repository holds content, not scripts.

```bash
pip install rynz
rynz new my-site && cd my-site
rynz serve
```

---

## Contents

- [Why rynz](#why-rynz)
- [Features](#features)
- [Quick start](#quick-start)
- [A site, file by file](#a-site-file-by-file)
- [Writing](#writing)
- [Configuration](#configuration)
- [Commands](#commands)
- [Templates and themes](#templates-and-themes)
- [Plugins](#plugins)
- [Deploying](#deploying)
- [Upgrading from 2.0](#upgrading-from-20)
- [Development](#development)
- [FAQ](#faq)

---

## Why rynz

- **Plain HTML out.** No `class` attributes, no inline `style=`, no JavaScript. The only `<script>` is JSON-LD, which is data and never runs. A test checks every page rynz generates.
- **Batteries included.** If your site needs it, it's a config switch, not a script in your repo.
- **Checks you'd otherwise get from a webmaster tool.** `rynz check` finds broken links and anchors, titles and descriptions that are too long or too short, missing alt text, forbidden markup, heavy pages and stale pages before Bing or Google do.
- **Small and readable.** Python 3.10+, three dependencies (markdown2, Jinja2, PyYAML), small single-purpose modules. Pillow is optional, for images.

## Features

| Area | What you get |
|---|---|
| Content | Markdown with tables, footnotes, task lists; posts and pages by one frontmatter field; drafts, series, related posts, pinned posts, data-driven pages from YAML/CSV |
| Dates | Created and updated dates from git (or frontmatter, or file times), `ago` filter, stale-page warnings |
| Markdown | Class-free syntax highlighting for Python, Bash, YAML, JSON, HTML, CSS, Go, SQL and diffs; heading anchors; callouts (`> [!NOTE]`); figures with captions; image width/height; lazy loading; link rewriting |
| SEO | One `rynz/head.html` partial: title, description, canonical, robots, Open Graph, Twitter card, icons, feeds, JSON-LD (WebSite, Person, BlogPosting, WebPage, CollectionPage, BreadcrumbList) |
| Images (`rynz[images]`) | A 1200×630 social card per page, responsive WebP sizes in `<picture>`, a favicon set from your logo |
| Feeds | RSS with full content and a browser-friendly XSL stylesheet, Atom, JSON Feed, per-tag feeds |
| Site files | `sitemap.xml` with images, `robots.txt` with an AI-crawler policy, `llms.txt` and `llms-full.txt`, IndexNow key and `rynz ping`, `security.txt`, `humans.txt`, OPML blogroll |
| Hosting | `_redirects` and `_headers` for GitLab Pages, Cloudflare Pages or Netlify; HTML redirects elsewhere; fingerprinted CSS for long caching |
| Small web | A Gemini capsule of your posts |
| Theme | **nss**: teal on a dark grid, light mode from the system, reduced motion respected, no classes |
| Tools | `serve` (local by default), `check`, `stats`, `migrate`, `init-ci`, `theme eject`, a public plugin API |

## Quick start

You need Python 3.10 or newer.

```bash
pip install rynz            # or: pip install "rynz[images]" for OG cards and WebP
rynz new my-site
cd my-site
rynz serve                  # http://127.0.0.1:5555, rebuilds when you save
```

Write a post:

```bash
rynz add post "Hardening sshd on a home server"
```

Build and check the site:

```bash
rynz build --check
```

The finished site is in `public/`. Upload it anywhere, or run `rynz init-ci gitlab` for a ready-made deploy pipeline.

## A site, file by file

```
my-site/
  rynz.yml                  the config (only site.title and site.url are required)
  content/
    _index.md               the home page text
    note/                   every note: a post (type: post) or a page
    _partials/              header.md, footer.md, gemini-header.gmi, any partial you like
  data/                     YAML or CSV for data-driven pages and home sections
  templates/                optional overrides of theme templates (rynz theme eject post.html)
  static/                   copied as-is: images, icons, files
  public/                   the built site (not committed)
  .rynz/                    cache (not committed)
```

URLs come from the file name: `content/note/vim.md` becomes `/vim`. Moving a note between folders never changes its URL.

## Writing

~~~markdown
---
title: Hardening sshd on a home server
description: The sshd settings I change on every new server, and why.
type: post
tags: [linux, security]
---

Plain **Markdown**. Code is highlighted without classes:

```bash
sudo systemctl restart sshd
```

> [!TIP]
> Callouts become an aside with a title.
~~~

| Field | Meaning |
|---|---|
| `title` | Required. Search engines like 30–60 characters |
| `description` | Meta description, feeds, cards. Aim for 120–160 characters |
| `type` | `post` (dated, in feeds, archive and home) or `page` (the default) |
| `tags` | A list; each tag gets a page |
| `created`, `updated` | Override the dates from git (`date` is an alias of `created`) |
| `draft` | Only built with `--drafts` and by `rynz serve` |
| `slug` | URL, if not the file name |
| `aliases` | Old URLs that should redirect here |
| `toc` | `true`, `false` or `auto` (on with 4+ headings); the site default is `content.toc` |
| `pinned`, `series`, `summary`, `image`, `noindex`, `nofeed`, `template`, `data`, `stale_after`, `head` | See the [content docs](https://rynz.de/content) |

## Configuration

Everything lives in `rynz.yml`. Only `site.title` and `site.url` are required; everything else has a default. Mistakes name the line, the key, what you wrote and what is allowed:

```
✗ rynz.yml:12  content.urls  expected one of clean, pretty, flat, got 'short'
```

A typical config:

```yaml
site:
  title: nih.ar
  name: nihar's page on the internet
  description: Notes on Linux, self-hosting and the small tools I build.
  url: https://nih.ar
  language: en-IN
  author: { name: Nihar Samantaray, email: hi@nihars.com, url: /nihar }
  logo: /logo.png

navigation:
  menu: [{ title: notes, url: /notes }, { title: now, url: /now }]

seo:
  og_image: auto             # a social card per page (needs rynz[images])

llms: { enabled: true, about: [nihar, now, uses] }
indexnow: { enabled: true, key: 5e1e0794f9aec601f786cc76103adfd2 }
robots: { ai: search-only }  # allow search agents, block training crawlers
hosting: { target: gitlab-pages }
```

`rynz config` prints every setting with its default; `rynz config --explain robots.ai` explains one. The full reference is at [rynz.de/config-reference](https://rynz.de/config-reference).

## Commands

| Command | What it does |
|---|---|
| `rynz new <dir>` | Create a site |
| `rynz add post\|page "Title"` | Start a draft with full frontmatter |
| `rynz build [--drafts] [--incremental] [--check] [--out DIR] [--clean]` | Build into `public/` |
| `rynz serve [--host] [--port] [--no-drafts] [--no-watch] [--open]` | Preview locally, rebuild on save |
| `rynz check [--strict] [--rule R] [--json]` | Run the rules engine on the built site |
| `rynz ping [--all] [--since REF] [--wait S] [--dry-run]` | Submit changed URLs to IndexNow |
| `rynz config [--explain KEY] [--validate]` | Show, explain or validate the config |
| `rynz migrate [--dry-run]` | Upgrade a 2.0 site in one step |
| `rynz init-ci gitlab\|github\|cloudflare\|rsync` | Write a deploy pipeline |
| `rynz images [--icons] [--og] [--webp]` | Favicon set from your logo; warm image caches |
| `rynz theme list\|show\|eject <file>` | Inspect the theme or override one template |
| `rynz plugins list` | Built-in features and plugins, on or off |
| `rynz stats` | Posts, pages, words, tags, page weights |
| `rynz clean` | Remove `public/` and `.rynz/` |

Every command takes `-C DIR`, `-q`, `-v` and `--no-color`; `rynz help <command>` shows examples.

## Templates and themes

Every template gets the same context:

| Name | What it is |
|---|---|
| `page` | The current page (home and list pages get a virtual page) |
| `site` | Title, name, URL, author, `posts`, `pages`, `tags`, `data` |
| `config` | The merged `rynz.yml` |
| `content` | The page body as HTML |
| `header`, `footer` | Rendered `_partials/header.md` and `footer.md` |
| `menu`, `footer_menu` | Links with a `current` flag |
| `list` | On list pages: `kind`, `title`, `description`, `items`, `groups` (by year) |
| `feeds` | Feed links for `<head>` |

`config` (the merged `rynz.yml`) is a global, so it is also there in partials and ejected templates.

Lookup order: the page's `template:` → your `templates/` → the theme → rynz's built-in partials (`rynz/head.html`, `rynz/meta.html`, `rynz/toc.html`, `rynz/prevnext.html`, `rynz/related.html`, `rynz/series.html`, `rynz/tags.html`, `rynz/search.html`). To change one, run `rynz theme eject post.html` and edit the copy.

The default theme, **nss**, uses [nss](https://gitlab.com/niharokz/nss), a classless stylesheet that recognises page structures from plain HTML. Set `theme_options: { accent: "#c2410c" }` to recolour it, or put your own `nss.css` in `static/` to replace it.

## Plugins

Built-in features and third-party plugins use the same API:

```python
from rynz.plugins import OutputFile

def register(api):
    @api.hook("page_rendered")
    def stamp(page, html):
        return html.replace("</footer>", "<p>Made by hand.</p></footer>")

    @api.generator
    def colophon(site, ctx):
        yield OutputFile("colophon.txt", f"{site.title} has {len(site.posts)} posts")
```

List a module or `.py` file under `plugins:` in `rynz.yml`, or publish a package with a `rynz.plugins` entry point. Hooks: `config_loaded`, `page_loaded`, `markdown_rendered`, `page_rendered`, `site_built`, `after_write`; plus `@api.generator`, `@api.check_rule`, `@api.filter` and `@api.template_global`. See [rynz.de/plugins](https://rynz.de/plugins).

## Deploying

```bash
rynz init-ci gitlab       # GitLab Pages + IndexNow ping
rynz init-ci github       # GitHub Pages
rynz init-ci cloudflare   # Cloudflare Pages (via GitLab CI)
rynz init-ci rsync        # deploy.sh for your own server
```

Each pipeline clones the full git history (for correct dates), runs `rynz build --check`, and deploys `public/`.

## Upgrading from 2.0

```bash
pip install -U rynz
rynz migrate --dry-run    # see every change
rynz migrate              # do it (needs a clean git tree)
rynz build --check
```

`migrate` converts `config.yml` to `rynz.yml`, moves the home/header/footer partials, and updates frontmatter line by line (`subtitle` → `description`, `date` → `updated`, the posts tag → `type: post`; quotes and order untouched). It turns `llms.py`, IndexNow and `gem.py` (its header text included) into config switches, keeps 2.0's behaviour with `content.toc: false` and `dates.format: "%Y-%m-%d"`, and lists the files you no longer need. Nothing is deleted for you.

## Development

```bash
git clone https://gitlab.com/niharokz/rynz && cd rynz
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests && mypy && pytest
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the code fits together, [CONTRIBUTING.md](CONTRIBUTING.md) for the rules, and [RELEASING.md](RELEASING.md) for publishing to PyPI.

## FAQ

**Can I use classes in my own content?** rynz strips `class` and `style` from what Markdown generates, but raw HTML you write stays as written. `rynz check` will flag it; remove `class` from `check.forbid` if you really want it.

**Does `rynz serve` reload the browser?** No: that would need JavaScript. Refresh after a rebuild.

**Why are my dates wrong in CI?** Shallow clones lose history. Set `GIT_DEPTH: 0` (GitLab) or `fetch-depth: 0` (GitHub); `rynz init-ci` does this for you.

**Where do logs go?** Nowhere on disk. rynz prints to the terminal; its cache is in `.rynz/` inside your site.

---

MIT licence · [rynz.de](https://rynz.de) · [Changelog](CHANGELOG.md)
