# Changelog

All notable changes to rynz. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

## [2.1.1] - 2026-12-19

Bug fixes and `rynz migrate` gaps found while moving nih.ar to 2.1. Existing 2.1.0 sites only change where noted.

### Fixed
- `robots.txt` now has its `Sitemap:` line and `robots.extra` text, and the Gemini index its RSS link: `config` is a global in every template (built-in, theme and ejected), so no generator can leave it out.
- Archive and tag pages group posts by the same date they are sorted by and show (`content.sort`), via the new `Page.sort_date`; posts inside a year are newest first.
- `rynz/meta.html` renders as one line with single spaces around each `·`.
- Heading `#` links are never added inside `_partials/`, nor on the home page (`_index.md`) unless `markdown.anchors_on_home: true`; headings keep their `id`.
- `meta.title-length` no longer flags the home page when its title is `site.name`.
- `rynz build --check` prints each static/generated overlap once (from the checks).
- CI: the publish jobs stop at the real error when the PyPI token exchange fails.

### Added
- `content.toc` (`auto` | `true` | `false`, default `auto`): the site-wide table-of-contents default; a page's `toc:` still wins.
- `dates.updated_label` and `dates.published_label` for the meta line.
- `build.fingerprint_keep_original` (also write `nss.css` next to `nss.<hash>.css`, for sites that link it) and `build.fingerprint_exclude`.
- `robots.list_ai`: with `ai: allow`, name every known AI crawler with `Allow: /`.

### Changed
- `rynz migrate`:
  - edits frontmatter line by line (renames `subtitle`/`date` in place, drops the posts tag in the list's own style, inserts `type: post` after `description`), so diffs show only real changes and keep quotes and order
  - reads `gem.py` as text (never runs it) and writes its title, intro and links to `content/_partials/gemini-header.gmi`
  - writes `content.toc: false` and `dates.format: "%Y-%m-%d"` to keep 2.0 behaviour, with a note for each
- `rynz init-ci gitlab`: the `indexnow` job uses the `pages` artifact and runs `rynz ping` without rebuilding; templates pin `rynz>=2.1.1,<2.2`.

## [2.1.0] - 2026-12-19

A fresh build of rynz: new package layout, new config, new theme, a rules engine and every site script built in. A 2.0 site upgrades with one command, `rynz migrate`.

### Added
- **Config `rynz.yml`** with a single schema behind defaults, validation (file, line, key, what is allowed, "did you mean"), `rynz config --explain KEY` and the docs reference.
- **Posts and pages by frontmatter**: `type: post` (pages are the default), no magic tag. URLs come from the slug, never the folder.
- **Dates from git**: `created` = first commit, `updated` = last commit, one batched `git log`, cached; frontmatter wins; shallow-clone warning. `dates.show`, `ago` filter.
- **Content model**: `summary`, `pinned`, `series` (with prev/next inside), `related` posts, data-driven pages (`data: projects.yml`), `stale_after`, `toc: auto`, home sections from `data/`.
- **Class-free highlighting** for Python, Bash, YAML, JSON, HTML, CSS, Go, SQL and diffs, using `<b> <i> <samp> <var> <strong> <em> <ins> <del>`; reads fine without CSS.
- **Markdown**: heading anchors, callouts (`> [!NOTE]` → `<aside>`), figures from image titles, `.md` link rewriting, `rel` on external links, footnotes in a labelled section.
- **SEO**: `rynz/head.html` (title template, description, canonical, robots, theme-color, icons, Open Graph, Twitter card, article times and tags, feed links, fingerprinted stylesheet) and JSON-LD (WebSite + Person, BlogPosting, WebPage, CollectionPage, BreadcrumbList).
- **Images** (`pip install rynz[images]`): a 1200×630 OG card per page, responsive WebP copies in `<picture>`, `rynz images --icons` for a favicon set; skipped with one notice without Pillow.
- **Feeds**: RSS with `content:encoded`, categories, channel image and an XSL stylesheet; Atom; JSON Feed 1.1; per-tag feeds.
- **Built-in site files**: `llms.txt` / `llms-full.txt`, IndexNow key + `rynz ping` (`--all`, `--since`, `--wait`, `--dry-run`, never fails CI), Gemini capsule (posts only, header partial), `security.txt` (expiry refreshed each build), `humans.txt`, `robots.txt` with `robots.ai: allow | search-only | block` from a data list of crawlers.
- **Hosting**: `hosting.target` writes `_redirects` (GitLab Pages, Cloudflare Pages, Netlify) and `_headers` with immutable caching for fingerprinted CSS and a strict CSP (Cloudflare Pages, Netlify).
- **Theme nss**: the classless nss stylesheet plus a small rynz layer; templates for home, post, page, list, tag and 404; built-in partials `rynz/meta.html`, `toc.html`, `prevnext.html`, `related.html`, `series.html`, `tags.html`, `search.html`; `theme_options` (accent, theme colours, home timeline, search).
- **One template context** for every template: `page, site, config, content, header, footer, menu, footer_menu, list, feeds`.
- **`rynz check`** rules engine with severities, `--strict`, `--rule`, `--json`, `check.ignore`: broken links and anchors, title/description length and duplicates, forbidden markup, `lang`, heading order, alt text, image size, page weight, stale pages, drafts linked from published pages, static/generated overlaps.
- **Commands**: `ping`, `images`, `theme list|show|eject`, `plugins list`, `stats`, `clean`, `help`; global `-C`, `-q`, `-v`, `--no-color`; examples in every `--help`.
- **`rynz migrate`** converts a 2.0 site: config, partials, frontmatter, `llms.py` / IndexNow / `gem.py` scripts to config switches, and lists leftovers. Refuses to run on a dirty git tree.
- **`rynz init-ci`** for GitLab Pages, GitHub Pages, Cloudflare Pages and rsync, with full git history.
- Plugin API v1: hooks `config_loaded`, `page_loaded`, `markdown_rendered`, `page_rendered`, `site_built`, `after_write`; `@generator`, `@check_rule`, `@filter`, `@template_global`. Built-in features use the same API.
- Logo, ARCHITECTURE.md, RELEASING.md, the rynz.de docs site in `docs/`, and an example site in `examples/blog/`.

### Changed
- Package moved to `src/rynz/`, built with hatchling. Dependencies: markdown2, Jinja2, PyYAML; Pillow only in `[images]`. `rich` and Pygments are no longer needed.
- `rynz serve` binds to 127.0.0.1 by default and warns, listing every address, when bound to a public one.
- Builds write to a temporary folder that is swapped in only on success. Static files no longer override generated ones: the generated file wins and the overlap is reported.
- The cache moved from `.rynz-cache.json` to the `.rynz/` folder.
- `rynz new` creates `content/note/`, `content/_index.md`, `content/_partials/`, `data/` and a `.gitignore` with `public/` and `.rynz/`.
- Releases publish to PyPI only from a `v*` tag, through PyPI Trusted Publishing.

### Removed
- `config.yml` and its 1.x key names (run `rynz migrate`).
- The `posts.tag` setting and hook names from 2.0 (`config`, `page`, `html`, `site`, `context`, `done`); using an old hook name explains its new name.
- Inline-style Pygments highlighting.

## [2.0.0] - 2026-10


A rewrite of rynz's internals. Sites built with 1.x keep working; see "Upgrading from rynz 1.x" in the README.

### Added
- Markdown extras on by default: tables, footnotes, fenced code, heading ids, task lists, strikethrough, lists right after a bold line.
- Code highlighting with Pygments as inline styles (no classes, no JavaScript); `markdown.highlight`.
- Frontmatter: `draft`, `updated`, `slug`, `template`, `image`, `aliases`, `noindex`, `nofeed`, `toc`, `head`; unknown fields kept as `page.extra`.
- Pages at any folder depth under `content/`.
- `sitemap.xml`, `robots.txt`, canonical URLs, Open Graph and Twitter tags in the default theme.
- Tag pages, per-tag feeds, a yearly archive, redirect pages for `aliases`, an OPML blogroll and Gemini capsule output.
- Data files: `data/*.yml` as `site.data`.
- Reading time, previous/next links and an optional table of contents.
- Lazy-loaded images with width and height read from the file.
- URL styles: `flat`, `clean`, `pretty`.
- A public plugin API (`register(rynz)`, six hooks, generators, filters). Built-in features use it.
- `rynz check`, `rynz migrate`, `rynz init-ci`, `rynz build --incremental`, `rynz serve --port` with clean URLs and rebuild on save, `python -m rynz`.
- A default theme (templates and nss.css) shipped as real files.
- Tests, including a byte-for-byte comparison against rynz 1.0.1 output.

### Changed
- Commands renamed: `create` → `new`, `deploy` → `build`, `test` → `check`. Old names still work in 2.0.
- `rynz config` now prints the resolved config and validates it, instead of editing it interactively.
- Config keys renamed (old names still read): `desc` → `description`, `mail` → `email`, `home_path` → `paths.output`, `content_path` → `paths.content`, `resource_path` → `paths.static`, `home_md`/`header_md`/`footer_md` → `partials.*`, `note_template`/`home_template` → `templates.*`, `feed_template` → `feed.template`.
- The feed's channel description is filled from `description`; its date comes from the newest post in the feed.
- Requires Python 3.10 or newer. Packaged with `pyproject.toml`; Pygments added as a dependency.

### Removed
- `rynz save`. Use git directly.

### Fixed
- Errors no longer pass silently: every problem names its file (and line), and the build exits non-zero.
- URLs built on Windows no longer contain backslashes.
- `rynz add` no longer overwrites an existing post.
- The output folder can't be set to a path whose deletion would remove your site's source.
- A site with no posts no longer crashes the feed.
- Templates are loaded once per build instead of once per page.

## 1.0.1 — 2025-04-29
- GitLab CI publishing to PyPI.

## 1.0.0 — 2025-04
- CLI commands `create`, `add`, `deploy`, `serve`, `config`, `test`, `save`.

## 0.9.9 (beta)
- Tag-based homepage visibility replaced `showInHome`.
