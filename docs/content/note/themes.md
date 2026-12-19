---
title: Themes in rynz and the default nss theme
description: The nss theme that ships with rynz, its options, how to recolour or replace its stylesheet, and what a theme folder of your own needs.
---

## nss

The default theme uses [nss](https://gitlab.com/niharokz/nss), a classless stylesheet that recognises page structures from plain HTML: the hero, cards, a timeline, tiles, callouts. rynz adds a small layer for code colours, heading anchors and older/newer cards. Light and dark follow the system; motion is off when the visitor asks for less.

## Options

```yaml
theme_options:
  accent: "#c2410c"     # recolour the accent
  posts_heading: notes  # heading above the home timeline
  home_posts: true      # show the timeline on the home page
  search: true          # search form on the archive and 404 pages
```

`rynz theme show` lists every option and its value.

## Fingerprinting

Stylesheets are served as `nss.<hash>.css` and linked through `asset()`. If other sites link your plain `nss.css`, keep it too:

```yaml
build:
  fingerprint_keep_original: true   # write nss.css as well as nss.<hash>.css
  fingerprint_exclude: [print.css]  # never hash these
```

## Your own stylesheet

Put `nss.css` in `static/` to replace the theme's stylesheet completely, or add a second stylesheet with an ejected `base.html`.

## A theme of your own

A theme is a folder with:

```
my-theme/
  theme.yml        name, version, stylesheet, bundle, options
  templates/       base.html, home.html, post.html, page.html, list.html, tag.html, 404.html
  static/          CSS and files copied into the site
```

Point `site.theme` at the folder. `bundle` files are joined into `stylesheet` and fingerprinted.
