"""Split a Markdown file into its YAML frontmatter and body, and write frontmatter back safely."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from rynz.errors import ContentError


def split(text: str, path: Path) -> tuple[dict[str, Any] | None, str]:
    """Return (frontmatter or None, body). Frontmatter sits between two `---` lines at the top."""
    text = text.lstrip("\ufeff")
    lines = text.splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.strip()), None)
    if start is None or lines[start].rstrip() != "---":
        return None, text
    for end in range(start + 1, len(lines)):
        if lines[end].rstrip() == "---":
            raw = "".join(lines[start + 1:end])
            try:
                data = yaml.safe_load(raw) or {}
            except yaml.YAMLError as exc:
                mark = getattr(exc, "problem_mark", None)
                line = start + 2 + mark.line if mark else None
                raise ContentError(f"invalid frontmatter: {getattr(exc, 'problem', exc)}", path, line) from exc
            if not isinstance(data, dict):
                raise ContentError("frontmatter must be key: value pairs", path, start + 1)
            return data, "".join(lines[end + 1:])
    raise ContentError("frontmatter starts with --- but never closes", path, start + 1)


def dump(meta: dict[str, Any], body: str) -> str:
    """Frontmatter + body as file text. Always yaml.safe_dump, never hand-built YAML."""
    head = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, default_flow_style=None, width=1000)
    return f"---\n{head}---\n{body if body.startswith(chr(10)) else chr(10) + body}"
