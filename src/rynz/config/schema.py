"""The single source of truth for rynz.yml: every key, its type, default, allowed values and help.

Defaults, validation, `rynz config --explain` and the docs' config reference are all built from SCHEMA.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

Section = dict[str, "Key | Section"]


@dataclass(frozen=True)
class Key:
    """One config key."""

    default: Any
    help: str
    types: tuple[type, ...] = ()           # empty = same type as the default
    choices: tuple[Any, ...] = ()           # allowed values, if limited
    required: bool = False
    free: bool = False                      # a mapping whose keys are not checked
    items: tuple[str, ...] = field(default=())  # required keys of each item in a list of mappings

    def allowed_types(self) -> tuple[type, ...]:
        if self.types:
            return self.types
        if isinstance(self.default, bool):
            return (bool,)
        if isinstance(self.default, int):
            return (int,)
        if isinstance(self.default, float):
            return (int, float)
        return (type(self.default),)


def _k(default: Any, help: str, **kw: Any) -> Key:
    return Key(default, help, **kw)


SCHEMA: Section = {
    "site": {
        "title": _k("", "Site title, shown in the header bar and feeds.", required=True),
        "name": _k("", "Long site name: the home page <title> and og:site_name. Defaults to title."),
        "description": _k("", "One-sentence description: home meta description, feeds, llms.txt."),
        "url": _k("", "Public address, starting with https://, without a trailing slash.", required=True),
        "language": _k("en", "Language tag for <html lang>, feeds and JSON-LD, e.g. en or en-IN."),
        "author": {
            "name": _k("", "Author name for meta tags, feeds and JSON-LD."),
            "email": _k("", "Author email (feeds, humans.txt)."),
            "url": _k("", "Author page, absolute or site-relative (e.g. /about)."),
            "job_title": _k("", "Job title for the Person in JSON-LD."),
            "same_as": _k([], "Profile URLs for the Person in JSON-LD (GitLab, Mastodon…)."),
        },
        "logo": _k("", "Logo path inside static/, used for icons, OG cards, feeds and JSON-LD."),
        "theme": _k("nss", "Theme name (built-in: nss) or a path to a theme folder."),
    },
    "paths": {
        "content": _k("content", "Folder with Markdown content."),
        "data": _k("data", "Folder with YAML/CSV data files."),
        "templates": _k("templates", "Folder with template overrides."),
        "static": _k("static", "Folder copied as-is into the output."),
        "output": _k("public", "Build output folder."),
    },
    "content": {
        "default_type": _k("page", "Type of a note without `type:` in its frontmatter.", choices=("page", "post")),
        "permalink": _k("{slug}", "URL pattern. Tokens: {slug} {year} {month} {folder}."),
        "urls": _k("clean", "clean: file x.html, link /x · pretty: /x/ · flat: /x.html",
                   choices=("clean", "pretty", "flat")),
        "sort": _k("created", "Order of posts: by created or by updated date.", choices=("created", "updated")),
        "drafts": _k(False, "Build drafts (draft: true) by default."),
        "reading_speed": _k(200, "Words per minute for reading time."),
        "related": _k(3, "How many related posts each post gets (0 turns it off)."),
        "toc": _k("auto", "Default table of contents: auto (4+ headings), true or false; a page's toc: wins.",
                  types=(str, bool), choices=("auto", True, False)),
    },
    "dates": {
        "source": _k("git", "Where created/updated come from; frontmatter always wins.",
                     choices=("git", "frontmatter", "file")),
        "show": _k("updated", "Which date the theme shows.", choices=("updated", "created", "both")),
        "format": _k("%d %b %Y", "strftime format of the `date` filter."),
        "updated_label": _k("Updated", "Label before the updated date in rynz/meta.html."),
        "published_label": _k("Published", "Label before the created date in rynz/meta.html."),
    },
    "home": {
        "limit": _k(12, "Posts listed on the home page."),
        "pinned_first": _k(True, "Put pinned posts (pinned: true) first on the home page."),
        "sections": _k([], "Data files (in data/) shown as card sections on the home page."),
    },
    "navigation": {
        "menu": _k([], "Header links: a list of {title, url}.", items=("title", "url")),
        "footer": _k([], "Footer links: a list of {title, url}.", items=("title", "url")),
    },
    "markdown": {
        "highlight": _k(True, "Class-free syntax highlighting of fenced code."),
        "anchors": _k(True, "Add a # link inside h2–h4 headings (never in _partials/)."),
        "anchors_on_home": _k(False, "Also add heading # links on the home page (_index.md)."),
        "callouts": _k(True, "Turn > [!NOTE] blockquotes into <aside> callouts."),
        "figures": _k(True, "Turn an image with a title into <figure> with a caption."),
        "rewrite_links": _k(True, "Rewrite .md/.html and absolute self-links to site URLs."),
        "external_links": {
            "rel": _k("noopener", "rel attribute added to external links ('' for none)."),
            "mark": _k(False, "Append ↗ to external links."),
        },
        "extras": _k(["fenced-code-blocks", "tables", "footnotes", "header-ids", "strike", "task_list", "toc",
                      "cuddled-lists"], "markdown2 extras."),
    },
    "seo": {
        "title_template": _k("{title}", "Page <title>. Tokens: {title} {site.title} {site.name}. Home uses site.name."),
        "default_image": _k("", "Social image when a page has none and og_image is off."),
        "og_image": _k("off", "auto: draw a 1200×630 card per page (needs rynz[images]), off, or a path."),
        "twitter_card": _k("summary_large_image", "Twitter card type.", choices=("summary", "summary_large_image")),
        "structured_data": _k(True, "Add JSON-LD (data, never executed) to every page."),
    },
    "feeds": {
        "rss": {
            "enabled": _k(True, "Write an RSS 2.0 feed."),
            "output": _k("rss.xml", "RSS file name."),
            "limit": _k(20, "Posts in the feed (0 = all)."),
            "full_content": _k(True, "Put the whole post in <content:encoded>."),
            "stylesheet": _k(True, "Add an XSL stylesheet so the feed reads well in a browser."),
        },
        "atom": {
            "enabled": _k(False, "Write an Atom feed."),
            "output": _k("atom.xml", "Atom file name."),
        },
        "json": {
            "enabled": _k(False, "Write a JSON Feed 1.1."),
            "output": _k("feed.json", "JSON Feed file name."),
        },
        "per_tag": _k(False, "Write an RSS feed per tag, linked from its tag page."),
    },
    "archive": {
        "enabled": _k(True, "Write a page listing every post by year."),
        "output": _k("notes", "Slug of the archive page."),
        "title": _k("All notes", "Archive page title."),
        "description": _k("", "Archive page meta description."),
    },
    "tags": {
        "enabled": _k(True, "Write a tags index and one page per tag."),
        "path": _k("tags", "Folder of the tag pages."),
        "title": _k("Tags", "Tags index title."),
        "description": _k("", "Tags index meta description."),
        "tag_title": _k("#{tag}", "Title of one tag page. Token: {tag}."),
        "tag_description": _k("", "Description of one tag page. Tokens: {tag} {count}."),
        "exclude": _k([], "Tags never shown or listed."),
    },
    "sitemap": {
        "enabled": _k(True, "Write sitemap.xml."),
        "images": _k(True, "Add <image:image> entries for local images."),
    },
    "robots": {
        "enabled": _k(True, "Write robots.txt."),
        "ai": _k("allow", "AI crawlers: allow, search-only (block training) or block.",
                 choices=("allow", "search-only", "block")),
        "extra": _k("", "Extra lines appended to robots.txt."),
        "list_ai": _k(False, "With ai: allow, also name every known AI crawler with Allow: /."),
    },
    "llms": {
        "enabled": _k(False, "Write /llms.txt (and /llms-full.txt)."),
        "full": _k(True, "Also write /llms-full.txt with every post in full."),
        "about": _k([], "Slugs listed under About in llms.txt."),
        "note": _k("", "One extra paragraph for llms.txt (licence, rules)."),
    },
    "indexnow": {
        "enabled": _k(False, "Write the IndexNow key file; `rynz ping` submits URLs."),
        "key": _k("", "Your IndexNow key (8–128 letters, digits or dashes)."),
        "endpoint": _k("https://api.indexnow.org/indexnow", "IndexNow API endpoint."),
    },
    "gemini": {
        "enabled": _k(False, "Write a Gemini capsule of your posts."),
        "output": _k("gem", "Capsule folder inside the output."),
        "header": _k("_partials/gemini-header.gmi", "Gemtext shown at the top of index.gmi (in content/)."),
        "log_path": _k("log", "Folder for post files inside the capsule."),
    },
    "security_txt": {
        "enabled": _k(False, "Write /.well-known/security.txt."),
        "contact": _k("", "Contact URI, e.g. mailto:you@example.com."),
        "expires_days": _k(365, "Expires is set this many days after each build."),
        "preferred_languages": _k("", "Comma-separated language tags."),
        "encryption": _k("", "URL of your public key."),
        "policy": _k("", "URL of your security policy."),
    },
    "humans_txt": {
        "enabled": _k(False, "Write /humans.txt."),
        "extra": _k("", "Extra text appended to humans.txt."),
    },
    "opml": {
        "enabled": _k(False, "Write an OPML blogroll from a data file."),
        "data": _k("blogroll", "Data file (in data/) with {title, url, feed} items."),
        "output": _k("blogroll.opml", "OPML file name."),
    },
    "search": {
        "engine": _k("https://duckduckgo.com/", "Search engine the rynz/search.html form posts to."),
        "param": _k("q", "Query parameter name."),
        "site_param": _k("sites", "Parameter that limits results to this site ('' to skip)."),
    },
    "redirects": {
        "enabled": _k(True, "Redirect old URLs listed in a page's `aliases:`."),
    },
    "hosting": {
        "target": _k("none", "Host: writes _headers/_redirects where the host reads them.",
                     choices=("none", "gitlab-pages", "cloudflare-pages", "netlify")),
        "csp": _k(True, "Add a strict Content-Security-Policy in _headers."),
    },
    "assets": {
        "fingerprint": _k(True, "Hash CSS file names (nss.3f2a1c.css) for long caching; use asset() in templates."),
    },
    "build": {
        "fingerprint_keep_original": _k(False, "Also write each fingerprinted CSS file under its plain name "
                                               "(for other sites that link it); pages still use the hashed one."),
        "fingerprint_exclude": _k([], "Static paths that are never fingerprinted, e.g. [nss.css]."),
    },
    "images": {
        "responsive": _k(True, "Make WebP sizes and <picture> for local images (needs rynz[images])."),
        "sizes": _k([480, 960, 1440], "Widths of the responsive WebP copies."),
        "max_kb": _k(200, "Warn about images larger than this."),
        "og_font": _k("", "TTF/OTF font for OG cards; empty uses Pillow's built-in font."),
    },
    "check": {
        "title_length": _k([30, 60], "Allowed <title> length [min, max]."),
        "description_length": _k([120, 160], "Allowed meta description length [min, max]."),
        "forbid": _k(["class", "style", "script"], "Markup to forbid; script means non-JSON-LD scripts."),
        "max_page_kb": _k(100, "Budget for HTML plus its local CSS, in KB."),
        "require_alt": _k(True, "Every <img> needs alt text."),
        "stale": {
            "pages": _k([], "Slugs that go stale (e.g. now)."),
            "after_days": _k(90, "Days after which those pages are stale."),
        },
        "ignore": _k([], "Rule ids, or rule:path pairs, to skip."),
    },
    "serve": {
        "host": _k("127.0.0.1", "Address for `rynz serve`; 0.0.0.0 exposes it to your network."),
        "port": _k(5555, "Port for `rynz serve`."),
    },
    "plugins": _k([], "Plugin modules or .py paths to load."),
    "theme_options": _k({}, "Overrides for the theme's options in theme.yml.", free=True),
    "extra": _k({}, "Anything you want in templates as config.extra.", free=True),
}

# Sections that accept `name: true/false` as shorthand for {enabled: …}
SHORTHAND = ("feeds.rss", "feeds.atom", "feeds.json", "archive", "tags", "sitemap", "robots", "llms",
             "indexnow", "gemini", "security_txt", "humans_txt", "opml", "redirects")


def walk(section: Section = SCHEMA, prefix: str = "") -> list[tuple[str, Key]]:
    """Every (dotted key, Key) in schema order."""
    out: list[tuple[str, Key]] = []
    for name, node in section.items():
        dotted = f"{prefix}{name}"
        if isinstance(node, Key):
            out.append((dotted, node))
        else:
            out.extend(walk(node, dotted + "."))
    return out


def lookup(dotted: str) -> Key | Section | None:
    node: Any = SCHEMA
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    found: Key | Section = node
    return found


def defaults(section: Section = SCHEMA) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, node in section.items():
        if isinstance(node, Key):
            value = node.default
            out[name] = list(value) if isinstance(value, list) else dict(value) if isinstance(value, dict) else value
        else:
            out[name] = defaults(node)
    return out
