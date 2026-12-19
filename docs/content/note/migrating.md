---
title: Migrating a rynz 2.0 site to 2.1 in one step
description: What rynz migrate changes when it upgrades a 2.0 site — config, partials, frontmatter and site scripts — and how to check the result before you commit.
---

```bash
pip install -U rynz
git status                 # migrate wants a clean tree
rynz migrate --dry-run     # every change, nothing written
rynz migrate
rynz build --check
git diff
```

## What changes

| 2.0 | 2.1 |
|---|---|
| `config.yml` | `rynz.yml`, every key mapped |
| `content/home.md` | `content/_index.md` |
| `content/header.md`, `footer.md` | `content/_partials/` |
| `homefooter:` | `content/_partials/home-footer.md` |
| `subtitle:` | `description:` |
| `date:` | `updated:` (`created` comes from git) |
| the posts tag (`posts.tag`) | `type: post`; the tag is removed |
| `plugins/llms.py` | `llms: { enabled: true, about: […] }` |
| `ci/indexnow.py` + key file | `indexnow: { enabled: true, key: … }` and `rynz ping` |
| `gem.py` | `gemini: true` and `_partials/gemini-header.gmi` |
| static `humans.txt`, `security.txt` | `humans_txt`, `security_txt` |
| archive/tag titles in the list template | `archive.title`, `tags.title`, `tags.tag_title` |
| `.rynz-cache.json` | `.rynz/` (in `.gitignore`) |

URLs stay the same: slugs and the URL style are kept. Nothing is deleted; the leftovers (old templates, scripts, static copies) are listed at the end for you to remove after checking the build. Replace the old pipeline with `rynz init-ci gitlab --force`.
