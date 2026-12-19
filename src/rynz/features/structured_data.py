"""JSON-LD for every page: WebSite + Person on home, BlogPosting, WebPage, CollectionPage, BreadcrumbList.

It is data (type="application/ld+json"), never executed.
"""

from __future__ import annotations

from typing import Any

from rynz.config import Config
from rynz.content.page import Page
from rynz.features.seo import page_title, social_image
from rynz.plugins.api import PluginAPI
from rynz.render.filters import iso

NAME = "structured_data"


def enabled(config: Config) -> bool:
    return bool(config.seo.structured_data)


def _person(site: Any) -> dict[str, Any]:
    author = site.author
    person: dict[str, Any] = {"@type": "Person", "@id": site.url + "/#person", "name": author.name or site.title,
                              "url": site.absolute(author.url) if author.url else site.url + "/"}
    if author.email:
        person["email"] = f"mailto:{author.email}"
    if author.job_title:
        person["jobTitle"] = author.job_title
    if site.logo:
        person["image"] = site.absolute(site.logo)
    if author.same_as:
        person["sameAs"] = list(author.same_as)
    return person


def _crumbs(page: Page, site: Any) -> dict[str, Any]:
    items = [("Home", site.url + "/")]
    if page.type == "post" and site.config.archive.enabled:
        items.append((site.config.archive.title, site.absolute("/" + site.config.archive.output)))
    if page.type == "list" and page.slug.startswith(site.config.tags.path + "/"):
        items.append((site.config.tags.title, site.absolute("/" + site.config.tags.path)))
    items.append((page.title, page.permalink))
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": url} for i, (name, url) in enumerate(items, 1)]}


def graph(page: Page, site: Any) -> dict[str, Any] | None:
    if page.noindex or page.type in ("404", "redirect"):
        return None
    website = {"@type": "WebSite", "@id": site.url + "/#website", "url": site.url + "/", "name": site.name,
               "description": site.description, "inLanguage": site.language,
               "publisher": {"@id": site.url + "/#person"}}
    image = social_image(page, site)
    title = page_title(page, site)
    if page.type == "home":
        nodes: list[dict[str, Any]] = [website, _person(site)]
    elif page.type == "post":
        post: dict[str, Any] = {
            "@type": "BlogPosting", "headline": page.title, "description": page.description, "url": page.permalink,
            "mainEntityOfPage": page.permalink, "inLanguage": site.language,
            "author": {"@id": site.url + "/#person"}, "publisher": {"@id": site.url + "/#person"},
            "isPartOf": {"@id": site.url + "/#website"}, "wordCount": page.words,
        }
        if page.created:
            post["datePublished"] = iso(page.created)
        if page.last_updated:
            post["dateModified"] = iso(page.last_updated)
        if page.tags:
            post["keywords"] = ", ".join(t for t in page.tags if t not in site.config.tags.exclude)
        if image:
            post["image"] = image
        nodes = [post, _crumbs(page, site), _person(site)]
    else:
        kind = "CollectionPage" if page.type == "list" else "WebPage"
        node: dict[str, Any] = {"@type": kind, "name": title, "description": page.description or site.description,
                                "url": page.permalink, "inLanguage": site.language,
                                "isPartOf": {"@id": site.url + "/#website"}}
        if page.last_updated:
            node["dateModified"] = iso(page.last_updated)
        nodes = [node, _crumbs(page, site)]
    return {"@context": "https://schema.org", "@graph": nodes}


def register(api: PluginAPI) -> None:
    api.template_global("structured_data")(graph)
