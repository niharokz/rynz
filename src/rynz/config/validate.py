"""Check a merged config against the schema; every problem names the key, what was given and what's allowed."""

from __future__ import annotations

import difflib
from typing import Any

from rynz.config.schema import SCHEMA, Key, Section


def _type_name(types: tuple[type, ...]) -> str:
    names = {bool: "true/false", int: "a number", float: "a number", str: "text", list: "a list", dict: "a mapping"}
    return " or ".join(dict.fromkeys(names.get(t, t.__name__) for t in types))


def _check_value(key: str, spec: Key, value: Any) -> list[tuple[str, str]]:
    types = spec.allowed_types()
    if isinstance(value, bool) and bool not in types:
        return [(key, f"expected {_type_name(types)}, got {value!r}")]
    if not isinstance(value, types):
        return [(key, f"expected {_type_name(types)}, got {value!r}")]
    if spec.choices and value not in spec.choices:
        allowed = ", ".join(str(c) for c in spec.choices)
        return [(key, f"expected one of {allowed}, got {value!r}")]
    if spec.items and isinstance(value, list):
        for i, item in enumerate(value):
            missing = [k for k in spec.items if not isinstance(item, dict) or not item.get(k)]
            if missing:
                return [(f"{key}[{i}]", f"each item needs {', '.join(spec.items)} (missing {', '.join(missing)})")]
    if spec.required and not value:
        return [(key, "is required")]
    return []


def validate(data: dict[str, Any], section: Section = SCHEMA, prefix: str = "") -> list[tuple[str, str]]:
    """Return (dotted key, message) pairs; empty means valid."""
    problems: list[tuple[str, str]] = []
    for name, value in data.items():
        dotted = f"{prefix}{name}"
        spec = section.get(name)
        if spec is None:
            close = difflib.get_close_matches(name, list(section), n=1)
            hint = f" — did you mean `{prefix}{close[0]}`?" if close else ""
            problems.append((dotted, f"unknown key{hint}"))
        elif isinstance(spec, Key):
            problems.extend(_check_value(dotted, spec, value))
        elif not isinstance(value, dict):
            problems.append((dotted, f"expected a mapping of settings, got {value!r}"))
        else:
            problems.extend(validate(value, spec, dotted + "."))
    return problems


def check_semantics(cfg: dict[str, Any]) -> list[tuple[str, str]]:
    """Rules that need more than one key or a format check."""
    from rynz.config.schema import walk

    problems: list[tuple[str, str]] = []
    for dotted, spec in walk():
        if spec.required:
            section, _, name = dotted.rpartition(".")
            node = cfg
            for part in section.split("."):
                node = node.get(part, {})
            if not node.get(name):
                problems.append((dotted, "is required"))
    url = cfg["site"]["url"]
    if url and not str(url).startswith(("http://", "https://")):
        problems.append(("site.url", f"must start with https:// (or http://), got {url!r}"))
    og = cfg["seo"]["og_image"]
    if og not in ("auto", "off") and not str(og).startswith("/"):
        problems.append(("seo.og_image", f"expected auto, off or a path starting with /, got {og!r}"))
    key = cfg["indexnow"]["key"]
    if cfg["indexnow"]["enabled"] and not (8 <= len(key) <= 128 and all(c.isalnum() or c == "-" for c in key)):
        problems.append(("indexnow.key", "needs 8–128 letters, digits or dashes when indexnow is enabled"))
    if cfg["security_txt"]["enabled"] and not cfg["security_txt"]["contact"]:
        problems.append(("security_txt.contact", "is required when security_txt is enabled"))
    for name in ("title_length", "description_length"):
        pair = cfg["check"][name]
        if len(pair) != 2 or not all(isinstance(n, int) for n in pair) or pair[0] > pair[1]:
            problems.append((f"check.{name}", f"expected [min, max], got {pair!r}"))
    return problems
