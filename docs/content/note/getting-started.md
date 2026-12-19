---
title: Getting started with rynz in five minutes
description: Install rynz, create a site, write your first post, preview it locally and build it for publishing, in five minutes and six commands.
---

You need Python 3.10 or newer.

## Install

```bash
pip install rynz
```

For social cards and responsive images, install the images extra (it adds Pillow):

```bash
pip install "rynz[images]"
```

## Create a site

```bash
rynz new my-site
cd my-site
rynz serve
```

Open <http://127.0.0.1:5555>. `rynz serve` rebuilds when you save a file; refresh the browser to see it. It only listens on your own computer unless you pass `--host 0.0.0.0`.

## Write a post

```bash
rynz add post "Hardening sshd on a home server"
```

This creates `content/note/hardening-sshd-on-a-home-server.md` with every frontmatter field and `draft: true`. Write, then remove the `draft` line. See [content](/content) for the fields.

## Build

```bash
rynz build --check
```

The site is in `public/`. `--check` runs the [rules engine](/check) afterwards: broken links, titles that are too long, markup that isn't class-free.

## Publish

```bash
rynz init-ci gitlab
```

writes a GitLab Pages pipeline. There are also `github`, `cloudflare` and `rsync`. See [deploying](/deploying).

## Next

- [Configuration](/configuration): what goes in `rynz.yml`.
- [Templates](/templates): change how pages look.
- [Features](/features): everything that is one switch away.
