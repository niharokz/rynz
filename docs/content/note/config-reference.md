---
title: "rynz.yml reference: every setting and its default"
description: Every key rynz.yml accepts, with its default value and what it does, generated from the same schema rynz uses to validate your config.
toc: true
---

Generated from rynz's config schema. Only `site.title` and `site.url` are required. Run
`rynz config` to see your merged settings and `rynz config --explain KEY` for one key.

## site

| Key | Default | What it does |
|---|---|---|
| `site.title` | `""` | Site title, shown in the header bar and feeds. **Required.** |
| `site.name` | `""` | Long site name: the home page &lt;title&gt; and og:site_name. Defaults to title. |
| `site.description` | `""` | One-sentence description: home meta description, feeds, llms.txt. |
| `site.url` | `""` | Public address, starting with https://, without a trailing slash. **Required.** |
| `site.language` | `"en"` | Language tag for &lt;html lang&gt;, feeds and JSON-LD, e.g. en or en-IN. |
| `site.author.name` | `""` | Author name for meta tags, feeds and JSON-LD. |
| `site.author.email` | `""` | Author email (feeds, humans.txt). |
| `site.author.url` | `""` | Author page, absolute or site-relative (e.g. /about). |
| `site.author.job_title` | `""` | Job title for the Person in JSON-LD. |
| `site.author.same_as` | `[]` | Profile URLs for the Person in JSON-LD (GitLab, Mastodon…). |
| `site.logo` | `""` | Logo path inside static/, used for icons, OG cards, feeds and JSON-LD. |
| `site.theme` | `"nss"` | Theme name (built-in: nss) or a path to a theme folder. |

## paths

| Key | Default | What it does |
|---|---|---|
| `paths.content` | `"content"` | Folder with Markdown content. |
| `paths.data` | `"data"` | Folder with YAML/CSV data files. |
| `paths.templates` | `"templates"` | Folder with template overrides. |
| `paths.static` | `"static"` | Folder copied as-is into the output. |
| `paths.output` | `"public"` | Build output folder. |

## content

| Key | Default | What it does |
|---|---|---|
| `content.default_type` | `"page"` | Type of a note without `type:` in its frontmatter. Allowed: page, post. |
| `content.permalink` | `"{slug}"` | URL pattern. Tokens: {slug} {year} {month} {folder}. |
| `content.urls` | `"clean"` | clean: file x.html, link /x · pretty: /x/ · flat: /x.html Allowed: clean, pretty, flat. |
| `content.sort` | `"created"` | Order of posts: by created or by updated date. Allowed: created, updated. |
| `content.drafts` | `false` | Build drafts (draft: true) by default. |
| `content.reading_speed` | `200` | Words per minute for reading time. |
| `content.related` | `3` | How many related posts each post gets (0 turns it off). |
| `content.toc` | `"auto"` | Default table of contents: auto (4+ headings), true or false; a page's toc: wins. Allowed: auto, True, False. |

## dates

| Key | Default | What it does |
|---|---|---|
| `dates.source` | `"git"` | Where created/updated come from; frontmatter always wins. Allowed: git, frontmatter, file. |
| `dates.show` | `"updated"` | Which date the theme shows. Allowed: updated, created, both. |
| `dates.format` | `"%d %b %Y"` | strftime format of the `date` filter. |
| `dates.updated_label` | `"Updated"` | Label before the updated date in rynz/meta.html. |
| `dates.published_label` | `"Published"` | Label before the created date in rynz/meta.html. |

## home

| Key | Default | What it does |
|---|---|---|
| `home.limit` | `12` | Posts listed on the home page. |
| `home.pinned_first` | `true` | Put pinned posts (pinned: true) first on the home page. |
| `home.sections` | `[]` | Data files (in data/) shown as card sections on the home page. |

## navigation

| Key | Default | What it does |
|---|---|---|
| `navigation.menu` | `[]` | Header links: a list of {title, url}. |
| `navigation.footer` | `[]` | Footer links: a list of {title, url}. |

## markdown

| Key | Default | What it does |
|---|---|---|
| `markdown.highlight` | `true` | Class-free syntax highlighting of fenced code. |
| `markdown.anchors` | `true` | Add a # link inside h2–h4 headings (never in _partials/). |
| `markdown.anchors_on_home` | `false` | Also add heading # links on the home page (_index.md). |
| `markdown.callouts` | `true` | Turn &gt; [!NOTE] blockquotes into &lt;aside&gt; callouts. |
| `markdown.figures` | `true` | Turn an image with a title into &lt;figure&gt; with a caption. |
| `markdown.rewrite_links` | `true` | Rewrite .md/.html and absolute self-links to site URLs. |
| `markdown.external_links.rel` | `"noopener"` | rel attribute added to external links ('' for none). |
| `markdown.external_links.mark` | `false` | Append ↗ to external links. |
| `markdown.extras` | `["fenced-code-blocks", "tables", "footnotes", "header-ids", "strike", "task_list", "toc", "cuddled-lists"]` | markdown2 extras. |

## seo

| Key | Default | What it does |
|---|---|---|
| `seo.title_template` | `"{title}"` | Page &lt;title&gt;. Tokens: {title} {site.title} {site.name}. Home uses site.name. |
| `seo.default_image` | `""` | Social image when a page has none and og_image is off. |
| `seo.og_image` | `"off"` | auto: draw a 1200×630 card per page (needs rynz[images]), off, or a path. |
| `seo.twitter_card` | `"summary_large_image"` | Twitter card type. Allowed: summary, summary_large_image. |
| `seo.structured_data` | `true` | Add JSON-LD (data, never executed) to every page. |

## feeds

| Key | Default | What it does |
|---|---|---|
| `feeds.rss.enabled` | `true` | Write an RSS 2.0 feed. |
| `feeds.rss.output` | `"rss.xml"` | RSS file name. |
| `feeds.rss.limit` | `20` | Posts in the feed (0 = all). |
| `feeds.rss.full_content` | `true` | Put the whole post in &lt;content:encoded&gt;. |
| `feeds.rss.stylesheet` | `true` | Add an XSL stylesheet so the feed reads well in a browser. |
| `feeds.atom.enabled` | `false` | Write an Atom feed. |
| `feeds.atom.output` | `"atom.xml"` | Atom file name. |
| `feeds.json.enabled` | `false` | Write a JSON Feed 1.1. |
| `feeds.json.output` | `"feed.json"` | JSON Feed file name. |
| `feeds.per_tag` | `false` | Write an RSS feed per tag, linked from its tag page. |

## archive

| Key | Default | What it does |
|---|---|---|
| `archive.enabled` | `true` | Write a page listing every post by year. |
| `archive.output` | `"notes"` | Slug of the archive page. |
| `archive.title` | `"All notes"` | Archive page title. |
| `archive.description` | `""` | Archive page meta description. |

## tags

| Key | Default | What it does |
|---|---|---|
| `tags.enabled` | `true` | Write a tags index and one page per tag. |
| `tags.path` | `"tags"` | Folder of the tag pages. |
| `tags.title` | `"Tags"` | Tags index title. |
| `tags.description` | `""` | Tags index meta description. |
| `tags.tag_title` | `"#{tag}"` | Title of one tag page. Token: {tag}. |
| `tags.tag_description` | `""` | Description of one tag page. Tokens: {tag} {count}. |
| `tags.exclude` | `[]` | Tags never shown or listed. |

## sitemap

| Key | Default | What it does |
|---|---|---|
| `sitemap.enabled` | `true` | Write sitemap.xml. |
| `sitemap.images` | `true` | Add &lt;image:image&gt; entries for local images. |

## robots

| Key | Default | What it does |
|---|---|---|
| `robots.enabled` | `true` | Write robots.txt. |
| `robots.ai` | `"allow"` | AI crawlers: allow, search-only (block training) or block. Allowed: allow, search-only, block. |
| `robots.extra` | `""` | Extra lines appended to robots.txt. |
| `robots.list_ai` | `false` | With ai: allow, also name every known AI crawler with Allow: /. |

## llms

| Key | Default | What it does |
|---|---|---|
| `llms.enabled` | `false` | Write /llms.txt (and /llms-full.txt). |
| `llms.full` | `true` | Also write /llms-full.txt with every post in full. |
| `llms.about` | `[]` | Slugs listed under About in llms.txt. |
| `llms.note` | `""` | One extra paragraph for llms.txt (licence, rules). |

## indexnow

| Key | Default | What it does |
|---|---|---|
| `indexnow.enabled` | `false` | Write the IndexNow key file; `rynz ping` submits URLs. |
| `indexnow.key` | `""` | Your IndexNow key (8–128 letters, digits or dashes). |
| `indexnow.endpoint` | `"https://api.indexnow.org/indexnow"` | IndexNow API endpoint. |

## gemini

| Key | Default | What it does |
|---|---|---|
| `gemini.enabled` | `false` | Write a Gemini capsule of your posts. |
| `gemini.output` | `"gem"` | Capsule folder inside the output. |
| `gemini.header` | `"_partials/gemini-header.gmi"` | Gemtext shown at the top of index.gmi (in content/). |
| `gemini.log_path` | `"log"` | Folder for post files inside the capsule. |

## security_txt

| Key | Default | What it does |
|---|---|---|
| `security_txt.enabled` | `false` | Write /.well-known/security.txt. |
| `security_txt.contact` | `""` | Contact URI, e.g. mailto:you@example.com. |
| `security_txt.expires_days` | `365` | Expires is set this many days after each build. |
| `security_txt.preferred_languages` | `""` | Comma-separated language tags. |
| `security_txt.encryption` | `""` | URL of your public key. |
| `security_txt.policy` | `""` | URL of your security policy. |

## humans_txt

| Key | Default | What it does |
|---|---|---|
| `humans_txt.enabled` | `false` | Write /humans.txt. |
| `humans_txt.extra` | `""` | Extra text appended to humans.txt. |

## opml

| Key | Default | What it does |
|---|---|---|
| `opml.enabled` | `false` | Write an OPML blogroll from a data file. |
| `opml.data` | `"blogroll"` | Data file (in data/) with {title, url, feed} items. |
| `opml.output` | `"blogroll.opml"` | OPML file name. |

## search

| Key | Default | What it does |
|---|---|---|
| `search.engine` | `"https://duckduckgo.com/"` | Search engine the rynz/search.html form posts to. |
| `search.param` | `"q"` | Query parameter name. |
| `search.site_param` | `"sites"` | Parameter that limits results to this site ('' to skip). |

## redirects

| Key | Default | What it does |
|---|---|---|
| `redirects.enabled` | `true` | Redirect old URLs listed in a page's `aliases:`. |

## hosting

| Key | Default | What it does |
|---|---|---|
| `hosting.target` | `"none"` | Host: writes _headers/_redirects where the host reads them. Allowed: none, gitlab-pages, cloudflare-pages, netlify. |
| `hosting.csp` | `true` | Add a strict Content-Security-Policy in _headers. |

## assets

| Key | Default | What it does |
|---|---|---|
| `assets.fingerprint` | `true` | Hash CSS file names (nss.3f2a1c.css) for long caching; use asset() in templates. |

## build

| Key | Default | What it does |
|---|---|---|
| `build.fingerprint_keep_original` | `false` | Also write each fingerprinted CSS file under its plain name (for other sites that link it); pages still use the hashed one. |
| `build.fingerprint_exclude` | `[]` | Static paths that are never fingerprinted, e.g. [nss.css]. |

## images

| Key | Default | What it does |
|---|---|---|
| `images.responsive` | `true` | Make WebP sizes and &lt;picture&gt; for local images (needs rynz[images]). |
| `images.sizes` | `[480, 960, 1440]` | Widths of the responsive WebP copies. |
| `images.max_kb` | `200` | Warn about images larger than this. |
| `images.og_font` | `""` | TTF/OTF font for OG cards; empty uses Pillow's built-in font. |

## check

| Key | Default | What it does |
|---|---|---|
| `check.title_length` | `[30, 60]` | Allowed &lt;title&gt; length [min, max]. |
| `check.description_length` | `[120, 160]` | Allowed meta description length [min, max]. |
| `check.forbid` | `["class", "style", "script"]` | Markup to forbid; script means non-JSON-LD scripts. |
| `check.max_page_kb` | `100` | Budget for HTML plus its local CSS, in KB. |
| `check.require_alt` | `true` | Every &lt;img&gt; needs alt text. |
| `check.stale.pages` | `[]` | Slugs that go stale (e.g. now). |
| `check.stale.after_days` | `90` | Days after which those pages are stale. |
| `check.ignore` | `[]` | Rule ids, or rule:path pairs, to skip. |

## serve

| Key | Default | What it does |
|---|---|---|
| `serve.host` | `"127.0.0.1"` | Address for `rynz serve`; 0.0.0.0 exposes it to your network. |
| `serve.port` | `5555` | Port for `rynz serve`. |

## plugins

| Key | Default | What it does |
|---|---|---|
| `plugins` | `[]` | Plugin modules or .py paths to load. |

## theme_options

| Key | Default | What it does |
|---|---|---|
| `theme_options` | `{}` | Overrides for the theme's options in theme.yml. |

## extra

| Key | Default | What it does |
|---|---|---|
| `extra` | `{}` | Anything you want in templates as config.extra. |
