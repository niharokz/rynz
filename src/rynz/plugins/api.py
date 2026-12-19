"""The public plugin API. Built-in features and third-party plugins register through the same object.

A plugin is a module with `register(api)`:

    def register(api):
        @api.hook("page_rendered")
        def stamp(page, html):
            return html.replace("</main>", "<p>hi</p></main>")

        @api.generator
        def humans(site, ctx):
            yield OutputFile("hello.txt", "hi")
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from rynz.errors import ConfigError

API_VERSION = 1

# hook name → True if the hook returns a new value (a pipe), False if it only observes
HOOKS: dict[str, bool] = {
    "config_loaded": False,      # (config)
    "page_loaded": False,        # (page, site_config)
    "markdown_rendered": True,   # (page, html) -> html
    "page_rendered": True,       # (page, html) -> html
    "site_built": False,         # (site, files)
    "after_write": False,        # (site, written paths)
}
OLD_HOOKS = {"config": "config_loaded", "page": "page_loaded", "html": "markdown_rendered",
             "site": "site_built", "context": "page_rendered", "done": "after_write"}


@dataclass
class CheckRule:
    id: str
    severity: str
    fn: Callable[..., Iterable[Any]]
    plugin: str


@dataclass
class PluginAPI:
    hooks: dict[str, list[tuple[str, Callable[..., Any]]]] = field(
        default_factory=lambda: {name: [] for name in HOOKS})
    generators: list[tuple[str, Callable[..., Any]]] = field(default_factory=list)
    check_rules: list[CheckRule] = field(default_factory=list)
    filters: dict[str, Callable[..., Any]] = field(default_factory=dict)
    globals: dict[str, Any] = field(default_factory=dict)
    loaded: list[str] = field(default_factory=list)
    current: str = "rynz"

    def hook(self, name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        if name not in HOOKS:
            hint = f" (renamed to `{OLD_HOOKS[name]}` in rynz 2.1)" if name in OLD_HOOKS else ""
            raise ConfigError(f"plugin {self.current}: unknown hook `{name}`{hint}; "
                              f"hooks are {', '.join(HOOKS)}")

        def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.hooks[name].append((self.current, fn))
            return fn
        return deco

    def generator(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        """fn(site, ctx) yields OutputFile objects."""
        self.generators.append((self.current, fn))
        return fn

    def check_rule(self, rule_id: str, severity: str = "warning") -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """fn(page_facts, ctx) yields Issue objects (see rynz.check)."""
        if severity not in ("error", "warning", "info"):
            raise ConfigError(f"plugin {self.current}: severity must be error, warning or info")

        def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.check_rules.append(CheckRule(rule_id, severity, fn, self.current))
            return fn
        return deco

    def filter(self, name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """A Jinja filter available in every template."""
        def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.filters[name] = fn
            return fn
        return deco

    def template_global(self, name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """A function available in every template."""
        def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.globals[name] = fn
            return fn
        return deco

    # used by the build -----------------------------------------------------
    def emit(self, name: str, *args: Any) -> None:
        for _, fn in self.hooks[name]:
            fn(*args)

    def pipe(self, name: str, value: Any, *args: Any) -> Any:
        """Run a value-returning hook chain: each hook gets (*args, value) and returns the new value."""
        for _, fn in self.hooks[name]:
            result = fn(*args, value)
            if result is not None:
                value = result
        return value
