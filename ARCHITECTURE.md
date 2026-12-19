# rynz architecture

How rynz 2.1 is put together: the rules it follows, every package and module, the build pipeline and its data, and where to extend it. Read this before changing code. It holds no host paths or secrets.

---

## 1. Rules the code follows

| Rule | Where it is enforced |
|---|---|
| Generated HTML has no `class`, no `style=`, no executable `<script>` (JSON-LD only) | `markdown/blocks.py` strips markdown2's classes; the highlighter emits plain elements; theme templates use none; `tests/e2e/test_purity.py` greps every page |
| Templates, CSS and data live outside Python | `templates/rynz/`, `themes/nss/`, `data/ai_agents.yml`, `ci/`, `scaffold/` are package data |
| One config schema | `config/schema.py` drives defaults, validation, `config --explain` and the docs reference |
| Built-in features use the public plugin API | every module in `features/` has `NAME`, `enabled(config)`, `register(api)` |
| Nothing is written to `~` | rynz writes only to the output folder and the site's `.rynz/` cache; `log.py` never writes files |
| YAML is written with `yaml.safe_dump` only | `content/frontmatter.dump`, `cli/migrate.py` |
| User mistakes never show a traceback | everything raises `RynzError` (file, line, key, message); `cli/__init__.py` prints it |
| Three runtime dependencies | markdown2, Jinja2, PyYAML; Pillow only behind `rynz[images]` and `images.available()` |

## 2. Layout

```
src/rynz/
  __init__.py  __main__.py     version; `python -m rynz`
  errors.py                    RynzError (path, line, key), ConfigError, ContentError, BuildError(errors)
  log.py                       terminal output: ok/info/warn/error/debug/plain; -q/-v; colour on TTY
  cli/                         one module per command (NAME, SUMMARY, DESCRIPTION, EXAMPLES,
                               add_arguments, run); _common.py: global flags, help formatter
  config/
    schema.py                  SCHEMA: nested dict of Key(default, help, types, choices, required…)
    loader.py                  Config (read-only mapping + attribute access), find_root, load, merge,
                               shorthand (`llms: true`), key → line map for errors
    validate.py                type/choice/unknown-key checks, then cross-key rules (url, indexnow key…)
    explain.py                 `config --explain`, Markdown reference for the docs
    migrate_v20.py             plan(): read a 2.0 site, return a Plan (config, moves, rewrites, leftovers)
    migrate_text.py            line-by-line frontmatter edits; gem.py header read with ast (never run)
  content/
    frontmatter.py             split() and dump() (safe_dump)
    page.py                    Page and Series dataclasses, slugify
    loader.py                  discover() pages + drafts; _index.md; _partials/
    dates.py                   one batched `git log`, dirty-file handling, .rynz/dates.json cache
    urls.py                    output_for(), permalink_path(), assign() (clash detection)
    collections.py             sort, prev/next, series, related, tag index, by_year, home list
    data.py                    data/*.yml|csv
  markdown/
    renderer.py                markdown2 + post-processors → Rendered(html, toc, headings, images)
    highlight.py, languages.py class-free tokenizer and rules for python, bash, yaml, json, html, css,
                               go, sql (+ diff)
    blocks.py                  code blocks, class/style strip, footnotes, anchors, callouts, figures
    images.py                  width/height from file headers, lazy loading, local file lookup
    links.py                   .md/.html → URLs, self-links → relative, rel on external links
    html_utils.py              outside_pre(), attribute parse/render
  render/
    env.py                     Templates: Jinja env, lookup order, filters, globals
    context.py                 the context contract: Link, Feed, ListView, Partials, build()
    filters.py                 date, iso, rfc822, rfc3339, ago, absolutize (feeds), words…
    theme.py                   Theme from theme.yml, bundled stylesheet, built-in theme list
  templates/rynz/              built-in partials (head, meta, toc, prevnext, related, series, tags,
                               search) and feature templates (feed.xml, atom.xml, feed.xsl,
                               sitemap.xml, robots.txt, llms*.txt, gemini-*.gmi, security.txt,
                               humans.txt, _headers, _redirects, redirect.html, blogroll.opml)
  build/
    pipeline.py                Builder.build(), BuildContext (what generators get), report()
    site.py                    Site: posts, pages, tags, data, home, identity properties
    assets.py                  theme + site static, stylesheet bundle, fingerprint manifest
    writer.py                  safe_output_dir(), atomic full write (tmp + swap), incremental write
    outputs.py                 OutputFile(path, content | source, kind)
  features/                    __init__.FEATURES (ordered list); one module per feature
  images/                      og_card.py, sizes.py (WebP), icons.py; available() and NOTICE
  check/
    engine.py                  Issue, Rule, Report, CheckContext, run_checks(), print_report()
    parse.py                   one HTMLParser pass per page → Facts
    rules/                     links, meta, markup, images, weight, content
  serve/                       server.py (clean URLs, 404, no-store), watcher.py (mtime polling),
                               hosts.py (addresses for the 0.0.0.0 warning)
  plugins/
    api.py                     PluginAPI, HOOKS, CheckRule, API_VERSION
    loader.py                  features → entry points (`rynz.plugins`) → rynz.yml `plugins:`
  themes/nss/                  theme.yml, templates/*.html, static/nss.css (from the nss repo) + rynz.css
  scaffold/                    `rynz new` site and the `rynz add` note template
  ci/                          `rynz init-ci` templates
  data/ai_agents.yml           AI crawlers by purpose (training / search)
```

Outside `src/`: `tests/` (unit per area, e2e with snapshots in `tests/e2e/expected/`), `examples/blog/` (used by tests and docs), `docs/` (rynz.de, built by rynz), `assets/logo/` (made by `scripts/make_logo.py`), `scripts/` (docs generation, CI helpers).

## 3. The build pipeline

`build/pipeline.py: Builder.build()` runs these steps in order. Errors are collected per file and raised together as one `BuildError`.

| # | Step | Code | Hook fired |
|---|---|---|---|
| 1 | Load and validate `rynz.yml`; resolve the output folder safely | `config.load`, `writer.safe_output_dir` | — |
| 2 | Load features and plugins | `plugins.loader.load` | `config_loaded(config)` |
| 3 | Load the theme | `render.theme.load` | — |
| 4 | Discover notes (drafts kept aside), fill dates, assign URLs | `content.loader.discover`, `content.dates.apply`, `content.urls.assign` | `page_loaded(page, config)` |
| 5 | Collect static files, bundle and fingerprint CSS | `build.assets.collect` | — |
| 6 | Render Markdown for every page | `markdown.Renderer.render` | `markdown_rendered(page, html) → html` |
| 7 | Build the Site: posts, neighbours, series, related, tags, data, home | `Builder._site` | `page_loaded` for home |
| 8 | Render every page with its template | `BuildContext.render` + `render.context.build` | `page_rendered(page, html) → html` |
| 9 | Run generators in FEATURES order, then plugins | `features/*`, plugin `@generator`s | — |
| 10 | Merge static + generated (generated wins, overlaps reported) | — | `site_built(site, files)` |
| 11 | Write: full build to `.public.tmp`, swapped in on success; or incremental | `build.writer.write` | `after_write(site, written)` |

Data flowing between steps:

- **Page** (`content/page.py`): source, slug, title, body, meta, type, dates, tags, flags; filled later with url/permalink/output, html, toc, words, reading time, prev/next, series, related, images, og_image, data.
- **Site** (`build/site.py`): config, pages, posts, tags, data, home, drafts, build_date; helpers `page()`, `tag_url()`, `absolute()`.
- **BuildContext**: what generators get as `ctx`: `render(template, page, listing)`, `virtual(path, title)`, `output_for()`, `markdown()`, `manifest`, `theme`, `cache_dir`, `listed` (virtual pages for the sitemap), `notice()`.
- **OutputFile**: `path` (posix, inside output; `..` refused), `content` (str/bytes) or `source` (copied).

Feature order matters: archive and tags add their virtual pages to `ctx.listed` before the sitemap generator reads it; hosting runs after redirects.

## 4. Configuration

`schema.SCHEMA` is a nested dict of sections and `Key`s. `loader.load()`:

1. finds `rynz.yml` (start folder or a parent; a `config.yml` alone means "run migrate"),
2. reads YAML safely, expands shorthand (`gemini: true` → `{enabled: true}`),
3. validates the raw file (unknown keys get a "did you mean"), merges defaults, runs cross-key checks,
4. maps every problem to its line with `key_lines()` and raises `ConfigError` (or `BuildError` for several),
5. returns `Config`, a read-only mapping with attribute access (`config.site.url`) and `folder(name)`.

Adding a setting = adding a `Key` to the schema. It is then validated, has a default, shows up in `rynz config`, `--explain` and the generated reference.

## 5. Content and dates

- Every `*.md` under `content/` is a note unless a path part starts with `_` or `.`. `type: post` makes it a post; `content.default_type` decides the rest.
- URL = `content.permalink` (default `{slug}`) through `output_for()` with `content.urls`; the folder never matters unless the pattern uses `{folder}`. `404` always writes `404.html`.
- Lists sort and group by `Page.sort_date` (`content.sort`: created or updated, the other as fallback); `Page.year` uses it too, so years match the dates shown.
- Dates (`dates.source: git`): one `git log --format=%x00%cs --name-only --no-renames -- content/` → first and last commit per file, cached by HEAD in `.rynz/dates.json`. Untracked or modified files use their mtime for `updated`. Frontmatter always wins. A shallow clone prints a warning.

## 6. Markdown

`Renderer.render()` runs markdown2 with the configured extras plus `highlightjs-lang` (so markdown2 never calls Pygments and keeps the language), then, in order: code highlighting → strip class/style → footnotes → callouts → figures → anchors → images → links. Each post-processor skips `<pre>` blocks via `outside_pre()`, so code samples are never rewritten. `render(…, anchors=)` lets the pipeline turn heading links off for `_partials/` and (unless `markdown.anchors_on_home`) for `_index.md`.

The highlighter (`highlight.py`) compiles each language's ordered regex rules into one pattern; identifiers are classed as keyword, constant, builtin, or function (after `def`/`func`, or before `(`). Kinds map to `<b> <i> <samp> <var> <strong> <em>`; diffs use `<ins>/<del>`.

## 7. Templates and themes

`render/env.py` loads templates from: site `templates/` → theme `templates/` → `src/rynz/templates/`. The merged config is a Jinja global (`config`), so every template has it even when a generator passes only a few names. Filters and globals come from rynz plus every plugin's `@filter` / `@template_global` (the seo and structured_data features add `page_title`, `social_image`, `structured_data`). Every page template gets the context in `render/context.py`; list pages get a `ListView`.

A theme is a folder with `theme.yml` (`stylesheet`, `bundle`, `options`), `templates/` and `static/`. `bundle` files are joined into `stylesheet` (nss: `nss.css` + `rynz.css`), fingerprinted, and linked with `asset()`. A site's own `static/nss.css` replaces the theme's. `build.fingerprint_keep_original` also writes the plain name; `build.fingerprint_exclude` skips hashing.

## 8. Features

| Module | Output | Notes |
|---|---|---|
| seo | template globals | `page_title`, `social_image` |
| structured_data | template global | JSON-LD graph per page type |
| og_images | `og/<slug>.png` | sets `page.og_image` in `page_loaded`; cached in `.rynz/og/` |
| responsive_images | `<picture>` + `*-<w>.webp` | `markdown_rendered` hook; cached in `.rynz/images/` |
| archive, tags | list pages | `ListView`; virtual pages added to `ctx.listed` |
| feed | rss, atom, json, per-tag, feed.xsl | `absolutize` for readers |
| sitemap | sitemap.xml | home + pages + listed; image entries |
| robots | robots.txt | lists from `data/ai_agents.yml` |
| llms | llms.txt, llms-full.txt | |
| indexnow | `<key>.txt`; `submit()` used by `rynz ping` | never raises |
| gemini | `gem/index.gmi`, `gem/log/<slug>.gmi` | posts only; `to_gemtext()` |
| security_txt, humans_txt, opml | site files | |
| redirects | HTML meta-refresh pages | only when `hosting.target: none` |
| hosting | `_redirects`, `_headers` | `_headers` only for Cloudflare Pages / Netlify |

## 9. Check engine

`run_checks()` parses every built HTML file once into `Facts` (title, description, lang, links, ids, images, headings, stylesheets, forbidden markup), loads content for date/draft rules, then runs `Rule`s (scope `page` or `site`). Issues carry rule id, severity, file and line; `check.ignore` removes rule ids or `rule:path` pairs. Plugin rules come from `@api.check_rule`.

## 10. Serve

`serve/server.py` builds incrementally with drafts, serves `public/` with clean URLs and the site's 404 page, sends `Cache-Control: no-store`, and rebuilds when `watcher.py` sees an mtime change. It binds `127.0.0.1` unless told otherwise; for a public address it prints every address it can be reached at and a warning.

## 11. Extending rynz

- **A feature**: add `features/<name>.py` with `NAME`, `enabled`, `register`; add it to `FEATURES` at the right position; add its config keys to the schema; add templates to `templates/rynz/`; test it in `tests/unit/test_features.py`.
- **A check rule**: add a function returning `Issue`s to a module in `check/rules/` and list it in that module's `RULES`.
- **A command**: add `cli/<name>.py` with the five names and add it to `COMMANDS`; docs pick it up from argparse.
- **A highlighter language**: add a `Lang` to `markdown/languages.py` and its aliases to `LANGS`.

## 12. Testing

`pytest` runs unit tests per area and three e2e suites: `test_example_blog.py` (snapshots of key files; `RYNZ_UPDATE_SNAPSHOTS=1` refreshes them), `test_purity.py` (no class/style/script anywhere) and the migrate test on a 2.0-shaped fixture. CI also runs ruff, mypy (strict-ish), builds the docs with `check --strict`, and smoke-tests the wheel. Releasing: [RELEASING.md](RELEASING.md).
