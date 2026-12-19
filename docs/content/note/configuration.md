---
title: Configuring a rynz site with one rynz.yml file
description: How rynz.yml is organised, which two keys are required, how shorthand switches work, and how to read the errors rynz gives for a wrong value.
---

Everything lives in `rynz.yml` at the root of the site. Only `site.title` and `site.url` are required; every other key has a default.

```yaml
site:
  title: nih.ar
  name: nihar's page on the internet   # home <title> and og:site_name
  description: Notes on Linux, self-hosting and the tools I build.
  url: https://nih.ar
  language: en-IN
  author: { name: Nihar Samantaray, email: hi@nihars.com, url: /nihar }
  logo: /logo.png
```

## Sections

| Section | What it controls |
|---|---|
| `site` | Identity: title, name, URL, language, author, logo, theme |
| `paths` | Folders: content, data, templates, static, output |
| `content` | Default type, permalink pattern, URL style, sort order, drafts, related posts |
| `dates` | Where dates come from (git, frontmatter, file) and which one the theme shows |
| `home`, `navigation` | The home page list and sections; header and footer links |
| `markdown` | Highlighting, anchors, callouts, figures, link rewriting, markdown2 extras |
| `seo` | Title template, default image, OG cards, Twitter card, JSON-LD |
| `feeds`, `archive`, `tags`, `sitemap`, `robots` | Lists and site files |
| `llms`, `indexnow`, `gemini`, `security_txt`, `humans_txt`, `opml` | Optional features, off by default |
| `hosting`, `redirects`, `assets`, `images` | Host files, aliases, fingerprinting, the image pipeline |
| `check`, `serve`, `plugins` | The rules engine, the dev server, plugins |
| `theme_options`, `extra` | Free-form: theme options and your own values for templates |

Every key, with its default: [config reference](/config-reference).

## Shorthand

A section with an `enabled` key can be switched with a boolean:

```yaml
llms: true          # same as llms: { enabled: true }
feeds:
  atom: true
```

## Errors

A wrong value stops the build with the line, the key, what you wrote and what is allowed:

```console
✗ rynz.yml:12  content.urls  expected one of clean, pretty, flat, got 'short'
✗ rynz.yml:3   sitemapp  unknown key — did you mean `sitemap`?
```

## Commands

```bash
rynz config                         # every setting, merged with defaults
rynz config --explain robots.ai     # what one key does
rynz config --validate              # exit 1 on problems (for CI)
```
