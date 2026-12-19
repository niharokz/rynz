---
title: rynz check — the rules engine for a built site
description: The rules rynz check runs on your built site, their severities, how to run a group, ignore a rule or read the results as JSON in CI.
---

```bash
rynz check                 # errors fail
rynz check --strict        # warnings fail too
rynz check --rule meta     # one group, or one rule id
rynz check --json          # for scripts
rynz build --check         # build, then check
```

| Rule | Severity | Finds |
|---|---|---|
| `links.internal` | error | links to pages or files that don't exist |
| `links.anchor` | error | `#id` that isn't on the target page |
| `meta.title-missing` | error | pages without `<title>` |
| `meta.title-length` | warning | titles outside `check.title_length` (30–60); the home page is skipped when its title is `site.name` |
| `meta.description-missing` / `-length` | warning | descriptions missing or outside 120–160 |
| `meta.duplicates` | warning | the same title or description on several pages |
| `markup.forbidden` | error | `class`, `style` or executable `<script>` (`check.forbid`) |
| `markup.lang` | error | `<html>` without `lang` |
| `markup.heading-order` | warning | skipped heading levels |
| `images.alt` | error | images without alt text |
| `images.size` | warning | images larger than `images.max_kb` |
| `weight.page` | warning | HTML plus its CSS over `check.max_page_kb` (100 KB) |
| `content.stale` | warning | pages in `check.stale.pages` (or with `stale_after`) not updated in time |
| `content.draft-linked` | error | published pages linking to a draft |
| `static.overlap` | info | static files a feature also generates |

Skip rules with `check.ignore: [meta.title-length, "links.internal:old/index.html"]`. Plugins add rules with `@api.check_rule`.
