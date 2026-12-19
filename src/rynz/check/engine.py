"""The check engine: run rules over the built site and report issues with severities.

Rules live in rynz.check.rules.* and plugins can add more with @api.check_rule.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from rynz import log

SEVERITIES = ("error", "warning", "info")


@dataclass
class Issue:
    rule: str
    message: str
    file: str = ""
    line: int | None = None
    severity: str = ""             # filled from the rule when empty


@dataclass
class Rule:
    id: str
    severity: str
    fn: Callable[..., Iterable[Issue]]
    scope: str = "page"            # page: fn(facts, ctx) · site: fn(ctx)
    source: str = "rynz"


@dataclass
class Report:
    issues: list[Issue] = field(default_factory=list)
    pages: int = 0

    def count(self, severity: str) -> int:
        return sum(1 for i in self.issues if i.severity == severity)

    def failed(self, strict: bool = False) -> bool:
        return self.count("error") > 0 or (strict and self.count("warning") > 0)


@dataclass
class CheckContext:
    """Shared, site-wide information for rules."""

    config: Any
    out: Path
    pages: list[Any] = field(default_factory=list)          # Facts for every HTML page
    by_rel: dict[str, Any] = field(default_factory=dict)
    content: list[Any] = field(default_factory=list)        # Page objects from content/ (published)
    drafts: list[Any] = field(default_factory=list)         # unpublished drafts
    today: Any = None


def _registry() -> list[Rule]:
    from rynz.check.rules import content, images, links, markup, meta, weight

    rules: list[Rule] = []
    for module in (links, meta, markup, images, weight, content):
        rules.extend(module.RULES)
    return rules


def _ignored(issue: Issue, ignore: list[str]) -> bool:
    for item in ignore:
        rule, _, path = str(item).partition(":")
        if (issue.rule == rule or issue.rule.startswith(rule + ".")) and (not path or issue.file == path):
            return True
    return False


def run_checks(config: Any, out: Path, only: list[str] | None = None, extra: list[Rule] | None = None) -> Report:
    """Check every HTML file in out. `only` limits to rule ids (or prefixes like `meta`)."""
    import datetime as dt

    from rynz.check.parse import parse
    from rynz.content import dates, loader

    ctx = CheckContext(config=config, out=out, today=dt.date.today())
    for path in sorted(out.rglob("*.html")):
        facts = parse(path, out)
        ctx.pages.append(facts)
        ctx.by_rel[facts.rel] = facts
    try:
        published, drafts = loader.discover(config, drafts=False)
        dates.apply(published + drafts, config, config.root / ".rynz")
        from rynz.content.urls import assign

        assign(published + drafts, config)
        ctx.content, ctx.drafts = published, drafts
    except Exception as exc:  # content problems are the build's job; checks still run on the HTML
        log.debug(f"check: content not loaded: {exc}")
    rules = _registry() + (extra or [])
    if only:
        rules = [r for r in rules if any(r.id == o or r.id.startswith(o + ".") for o in only)]
    report = Report(pages=len(ctx.pages))
    ignore = list(config.check.ignore)
    for rule in rules:
        found: Iterable[Issue]
        if rule.scope == "site":
            found = rule.fn(ctx)
        else:
            found = (issue for facts in ctx.pages for issue in rule.fn(facts, ctx))
        for issue in found:
            issue.severity = issue.severity or rule.severity
            issue.rule = issue.rule or rule.id
            if not _ignored(issue, ignore):
                report.issues.append(issue)
    order = {s: i for i, s in enumerate(SEVERITIES)}
    report.issues.sort(key=lambda i: (order.get(i.severity, 9), i.file, i.line or 0))
    return report


def print_report(report: Report, as_json: bool = False) -> None:
    if as_json:
        log.plain(json.dumps([asdict(i) for i in report.issues], indent=1))
        return
    for issue in report.issues:
        where = f"{issue.file}:{issue.line}" if issue.line else issue.file
        text = f"{where}  {issue.message}  [{issue.rule}]" if where else f"{issue.message}  [{issue.rule}]"
        if issue.severity == "error":
            log.error(text)
        elif issue.severity == "warning":
            log.warn(text)
        else:
            log.info(f"  {text}")
    summary = (f"checked {report.pages} pages: {report.count('error')} errors, {report.count('warning')} warnings, "
               f"{report.count('info')} notes")
    (log.ok if not report.failed() else log.info)(summary)
