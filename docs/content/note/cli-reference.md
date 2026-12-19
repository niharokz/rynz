---
title: Command-line reference for every rynz command
description: Every rynz command with its options and examples, generated from the same argparse definitions the rynz CLI uses, so it is always current.
toc: true
---

Every command accepts `-C DIR`, `-q`, `-v` and `--no-color`. `rynz help <command>` prints the same text.

## rynz new

Create a new site.

```
rynz new [-h] [-C DIR] [-q] [-v] [--no-color] [--title TITLE] [--theme {nss}] folder

Create a site folder with rynz.yml, sample content in content/note/, a home page,
a data file, a footer partial and a .gitignore that keeps public/ and .rynz/ out of git.

positional arguments:
  folder         folder to create (must be empty or missing)

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --title TITLE  site title (default: the folder name)
  --theme {nss}  theme (default: nss)

examples:
  rynz new my-site
  rynz new blog --title "Ada's notes"
```

## rynz add

Start a new post or page as a draft.

```
rynz add [-h] [-C DIR] [-q] [-v] [--no-color] [--slug SLUG] [--folder FOLDER]
                {post,page} title

Create content/note/<slug>.md with full frontmatter and length hints for the title and
description, marked `draft: true` so it is only built with --drafts or by `rynz serve`.

positional arguments:
  {post,page}      post (dated, in feeds) or page
  title            the title, in quotes

options:
  -h, --help       show this help message and exit
  -C, --dir DIR    run as if started in DIR (default: current folder)
  -q, --quiet      only print warnings and errors
  -v, --verbose    print more detail
  --no-color       no coloured output (also: NO_COLOR=1)
  --slug SLUG      file name / URL (default: from the title)
  --folder FOLDER  folder inside content/ (default: note)

examples:
  rynz add post "Hardening sshd on a home server"
  rynz add page "Uses" --slug uses
```

## rynz build

Build the site into public/.

```
rynz build [-h] [-C DIR] [-q] [-v] [--no-color] [--drafts] [--incremental] [--check]
                  [--strict] [--out DIR] [--clean]

Build the site: Markdown from content/, templates from templates/ and the theme,
static files from static/, and every feature switched on in rynz.yml.
A full build writes to a temporary folder and swaps it in only when it succeeds.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --drafts       include drafts (draft: true)
  --incremental  only write changed files; keep the output folder
  --check        run `rynz check` after building
  --strict       with --check: warnings fail the build too
  --out DIR      build into DIR instead of paths.output
  --clean        remove the .rynz/ cache before building

examples:
  rynz build
  rynz build --drafts --out preview
  rynz build --check            build, then run `rynz check`
  rynz build --clean            also drop the .rynz/ cache first
```

## rynz serve

Preview the site locally and rebuild on save.

```
rynz serve [-h] [-C DIR] [-q] [-v] [--no-color] [--host HOST] [--port PORT] [--no-drafts]
                  [--no-watch] [--open]

Build the site (drafts included, marked "draft"), serve it with clean URLs and rebuild
when a file changes. Binds to 127.0.0.1 by default, so only this computer can open it.
With --host 0.0.0.0 it lists every address it is reachable at and warns you.
Nothing is injected into pages: refresh the browser after a rebuild.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --host HOST    address to bind (default: serve.host, 127.0.0.1)
  --port PORT    port (default: serve.port, 5555)
  --no-drafts    hide drafts
  --no-watch     don't rebuild on changes
  --open         open the site in your browser

examples:
  rynz serve
  rynz serve --port 8000 --open
  rynz serve --host 0.0.0.0        share with your phone on the same network
```

## rynz check

Check the built site: links, titles, markup, weight….

```
rynz check [-h] [-C DIR] [-q] [-v] [--no-color] [--strict] [--rule R] [--json]

Run the rules engine on the built site (run `rynz build` first). Rules have a severity:
errors fail the check, warnings fail it with --strict, notes never do.

rule groups: links · meta · markup · images · weight · content · static

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --strict       warnings fail the check too
  --rule R       only run rule R (id or group); repeatable
  --json         print issues as JSON

examples:
  rynz check
  rynz check --strict
  rynz check --rule meta --rule links.anchor
  rynz check --json > report.json
```

## rynz ping

Tell IndexNow (Bing, Yandex…) which URLs changed.

```
rynz ping [-h] [-C DIR] [-q] [-v] [--no-color] [--all] [--since REF] [--wait SECONDS]
                 [--dry-run]

Submit URLs to IndexNow. Which URLs:
  --all          every URL in the built sitemap
  --since REF    pages whose files changed since a git commit (in GitLab CI this defaults to
                 $CI_COMMIT_BEFORE_SHA), plus the home page, archive and feed
  (neither)      pages whose sitemap <lastmod> changed since the last successful ping,
                 remembered in .rynz/ping.json
Network errors never fail: rynz ping always exits 0 unless the setup is wrong.

options:
  -h, --help      show this help message and exit
  -C, --dir DIR   run as if started in DIR (default: current folder)
  -q, --quiet     only print warnings and errors
  -v, --verbose   print more detail
  --no-color      no coloured output (also: NO_COLOR=1)
  --all           submit every URL in the sitemap
  --since REF     submit pages changed since this git commit
  --wait SECONDS  sleep first (let the deploy finish)
  --dry-run       print the URLs, send nothing

examples:
  rynz ping --dry-run
  rynz ping --all
  rynz ping --since HEAD~1 --wait 90     give the host time to publish first
```

## rynz config

Show the merged config, explain a key, or validate.

```
rynz config [-h] [-C DIR] [-q] [-v] [--no-color] [--explain KEY] [--validate] [--reference]

Print rynz.yml merged with every default, explain what a key does, or just validate.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --explain KEY  describe a key or section
  --validate     only validate; exit 1 on problems
  --reference    print the full reference as Markdown

examples:
  rynz config
  rynz config --explain seo.og_image
  rynz config --explain feeds
  rynz config --validate
```

## rynz migrate

Upgrade a rynz 2.0 site to 2.1 in one step.

```
rynz migrate [-h] [-C DIR] [-q] [-v] [--no-color] [--from {2.0}] [--dry-run] [--force]

Convert config.yml to rynz.yml, move home/header/footer into content/_index.md and
content/_partials/, update frontmatter (subtitle → description, date → updated, the posts tag →
type: post) and switch site scripts (llms, IndexNow, gem.py) to built-in features.
Nothing is deleted: files you no longer need are listed at the end. Run with --dry-run first.
The git working tree must be clean (or pass --force), so `git diff` shows exactly what changed.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --from {2.0}   version to migrate from
  --dry-run      show what would change, change nothing
  --force        run even with uncommitted git changes

examples:
  rynz migrate --dry-run
  rynz migrate
```

## rynz init-ci

Write a deploy file: GitLab Pages, GitHub Pages, Cloudflare Pages or rsync.

```
rynz init-ci [-h] [-C DIR] [-q] [-v] [--no-color] [--force] {cloudflare,github,gitlab,rsync}

Write a CI/deploy file that builds with full git history (GIT_DEPTH: 0, for git dates),
runs `rynz build --check`, deploys, and pings IndexNow where it applies.

positional arguments:
  {cloudflare,github,gitlab,rsync}

options:
  -h, --help                    show this help message and exit
  -C, --dir DIR                 run as if started in DIR (default: current folder)
  -q, --quiet                   only print warnings and errors
  -v, --verbose                 print more detail
  --no-color                    no coloured output (also: NO_COLOR=1)
  --force                       overwrite an existing file (a .bak copy is kept)

examples:
  rynz init-ci gitlab
  rynz init-ci github
  rynz init-ci cloudflare
  rynz init-ci rsync
```

## rynz images

Make icons from your logo, or warm the OG card / WebP caches (needs rynz[images]).

```
rynz images [-h] [-C DIR] [-q] [-v] [--no-color] [--icons] [--og] [--webp] [--force]

--icons  write favicon.ico, icon-192.png, icon-512.png and apple-touch-icon.png into static/
         from site.logo (a PNG, JPEG or WebP; SVG logos need a PNG copy)
--og     build the site with seo.og_image: auto to (re)draw every OG card
--webp   build the site to (re)make every responsive WebP copy
Cards and WebP copies are normally made by `rynz build`; this command is a shortcut.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)
  --icons        write the favicon set into static/
  --og           draw OG cards
  --webp         make responsive WebP copies
  --force        overwrite existing icons

examples:
  rynz images --icons
  rynz images --og --webp
```

## rynz theme

List themes, show the current one, or eject a template to override it.

```
rynz theme [-h] [-C DIR] [-q] [-v] [--no-color] [--force] {list,show,eject} [file]

list   built-in themes
show   the site's theme: version, templates, options
eject  copy a theme template (or a rynz/ partial) into templates/ so you can change it

positional arguments:
  {list,show,eject}
  file               template to eject, e.g. post.html or rynz/meta.html

options:
  -h, --help         show this help message and exit
  -C, --dir DIR      run as if started in DIR (default: current folder)
  -q, --quiet        only print warnings and errors
  -v, --verbose      print more detail
  --no-color         no coloured output (also: NO_COLOR=1)
  --force            overwrite an existing override

examples:
  rynz theme list
  rynz theme show
  rynz theme eject post.html
  rynz theme eject rynz/head.html
```

## rynz plugins

List built-in features and plugins with their on/off state.

```
rynz plugins [-h] [-C DIR] [-q] [-v] [--no-color] [{list}]

Show every built-in feature and loaded plugin, and whether it is switched on in rynz.yml.

positional arguments:
  {list}         list (default)

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)

examples:
  rynz plugins list
```

## rynz stats

Posts, pages, words, tags and page weights.

```
rynz stats [-h] [-C DIR] [-q] [-v] [--no-color]

Count the site's content and, if it has been built, list the heaviest pages.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)

examples:
  rynz stats
```

## rynz clean

Remove public/ and the .rynz/ cache.

```
rynz clean [-h] [-C DIR] [-q] [-v] [--no-color]

Delete the build output and rynz's cache folder. Your sources are never touched.

options:
  -h, --help     show this help message and exit
  -C, --dir DIR  run as if started in DIR (default: current folder)
  -q, --quiet    only print warnings and errors
  -v, --verbose  print more detail
  --no-color     no coloured output (also: NO_COLOR=1)

examples:
  rynz clean
```
