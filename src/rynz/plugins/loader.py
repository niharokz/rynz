"""Load built-in features and plugins (entry points `rynz.plugins`, or modules/paths listed in rynz.yml)."""

from __future__ import annotations

import importlib
import importlib.util
import sys
from dataclasses import dataclass
from importlib.metadata import entry_points
from pathlib import Path
from types import ModuleType

from rynz.config import Config
from rynz.errors import ConfigError
from rynz.plugins.api import API_VERSION, PluginAPI


@dataclass
class Loaded:
    name: str
    kind: str        # feature | plugin
    enabled: bool
    source: str


def _import(name: str, root: Path) -> ModuleType:
    path = (root / name) if name.endswith(".py") else None
    try:
        if path is not None:
            if not path.is_file():
                raise ConfigError(f"plugin file not found: {name}", root / "rynz.yml", key="plugins")
            spec = importlib.util.spec_from_file_location(f"rynz_site_plugin_{path.stem}", path)
            if spec is None or spec.loader is None:
                raise ConfigError(f"cannot load plugin {name}", path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            return module
        return importlib.import_module(name)
    except ImportError as exc:
        raise ConfigError(f"cannot import plugin `{name}`: {exc}", root / "rynz.yml", key="plugins") from exc


def _register(api: PluginAPI, module: ModuleType, name: str) -> None:
    needs = getattr(module, "REQUIRES_API", API_VERSION)
    if needs != API_VERSION:
        raise ConfigError(f"plugin {name} needs plugin API {needs}; this rynz has API {API_VERSION}")
    register = getattr(module, "register", None)
    if not callable(register):
        raise ConfigError(f"plugin {name} has no register(api) function")
    api.current = name
    register(api)
    api.current = "rynz"
    api.loaded.append(name)


def load(cfg: Config) -> tuple[PluginAPI, list[Loaded]]:
    """Register every enabled built-in feature, then every plugin. Returns the API and what was found."""
    from rynz.features import FEATURES

    api = PluginAPI()
    found: list[Loaded] = []
    for module in FEATURES:
        on = bool(module.enabled(cfg))
        found.append(Loaded(module.NAME, "feature", on, "built-in"))
        if on:
            _register(api, module, module.NAME)
    for ep in entry_points(group="rynz.plugins"):
        _register(api, ep.load(), ep.name)
        found.append(Loaded(ep.name, "plugin", True, f"entry point {ep.value}"))
    for name in cfg["plugins"]:
        module = _import(str(name), cfg.root)
        _register(api, module, str(name))
        found.append(Loaded(str(name), "plugin", True, "rynz.yml"))
    return api, found
