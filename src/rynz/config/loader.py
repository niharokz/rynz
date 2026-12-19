"""Read rynz.yml, expand shorthand, merge defaults, validate. Returns a read-only Config."""

from __future__ import annotations

import copy
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import yaml

from rynz.config.schema import SHORTHAND, defaults
from rynz.config.validate import check_semantics, validate
from rynz.errors import ConfigError

CONFIG_FILE = "rynz.yml"
LEGACY_FILE = "config.yml"


class Config(Mapping[str, Any]):
    """Read-only nested config with attribute access: config.site.title or config["site"]["title"]."""

    def __init__(self, data: dict[str, Any], root: Path | None = None):
        self._data = data
        self.root = root or Path(".")

    def __getitem__(self, key: str) -> Any:
        value = self._data[key]
        return Config(value, self.root) if isinstance(value, dict) else value

    def __getattr__(self, key: str) -> Any:
        if key.startswith("_"):
            raise AttributeError(key)
        try:
            return self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def __iter__(self) -> Iterator[str]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def get_path(self, dotted: str, default: Any = None) -> Any:
        node: Any = self._data
        for part in dotted.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def to_dict(self) -> dict[str, Any]:
        return copy.deepcopy(self._data)

    def folder(self, name: str) -> Path:
        """A configured folder (content, data, templates, static, output) as an absolute path."""
        return (self.root / self._data["paths"][name]).resolve()


def merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = value
    return out


def expand_shorthand(raw: dict[str, Any]) -> None:
    """`llms: true` → `llms: {enabled: true}`, also for nested feeds.rss."""
    for dotted in SHORTHAND:
        parts = dotted.split(".")
        node: dict[str, Any] = raw
        for part in parts[:-1]:
            child = node.get(part)
            node = child if isinstance(child, dict) else {}
        if isinstance(node.get(parts[-1]), bool):
            node[parts[-1]] = {"enabled": node[parts[-1]]}
    if isinstance(raw.get("feeds"), bool):
        on = raw["feeds"]
        raw["feeds"] = {"rss": {"enabled": on}}


def key_lines(text: str) -> dict[str, int]:
    """Map dotted keys to their 1-based line numbers in the YAML source."""
    lines: dict[str, int] = {}

    def visit(node: yaml.Node, prefix: str) -> None:
        if isinstance(node, yaml.MappingNode):
            for key_node, value_node in node.value:
                dotted = f"{prefix}{key_node.value}"
                lines[dotted] = key_node.start_mark.line + 1
                visit(value_node, dotted + ".")

    try:
        root = yaml.compose(text)
    except yaml.YAMLError:
        return lines
    if root is not None:
        visit(root, "")
    return lines


def find_root(start: Path | str = ".") -> Path:
    """The folder holding rynz.yml: start itself or one of its parents."""
    here = Path(start).resolve()
    for folder in (here, *here.parents):
        if (folder / CONFIG_FILE).is_file():
            return folder
    if (here / LEGACY_FILE).is_file():
        raise ConfigError("this is a rynz 2.0 site (config.yml) — run `rynz migrate` to upgrade it", here / LEGACY_FILE)
    raise ConfigError("rynz.yml not found here or in any parent folder — run `rynz new <folder>` to start a site",
                      here)


def read_raw(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    try:
        raw = yaml.safe_load(text) or {}
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        raise ConfigError(f"invalid YAML: {getattr(exc, 'problem', exc)}", path,
                          mark.line + 1 if mark else None) from exc
    if not isinstance(raw, dict):
        raise ConfigError("must be a mapping of keys to values", path)
    return raw, text


def load(root: Path | str = ".", overrides: dict[str, Any] | None = None) -> Config:
    """Load and validate rynz.yml from `root` (or a parent of it)."""
    root = find_root(root)
    path = root / CONFIG_FILE
    raw, text = read_raw(path)
    expand_shorthand(raw)
    lines = key_lines(text)
    problems = validate(raw)
    data = merge(defaults(), raw)
    if overrides:
        data = merge(data, overrides)
    if not problems:
        problems = check_semantics(data)
    if problems:
        errors = [ConfigError(msg, path, lines.get(key.split("[")[0]), key) for key, msg in problems]
        if len(errors) == 1:
            raise errors[0]
        from rynz.errors import BuildError

        raise BuildError(list(errors))
    site = data["site"]
    site["url"] = str(site["url"]).rstrip("/")
    site["name"] = site["name"] or site["title"]
    return Config(data, root)
