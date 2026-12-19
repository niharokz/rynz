# Contributing to rynz

Thanks for helping. rynz stays small on purpose, so the best changes make it simpler, fix something, or turn a script people keep writing into a config switch.

## Set up

```bash
git clone https://gitlab.com/niharokz/rynz.git
cd rynz
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests && mypy && pytest
```

Read [ARCHITECTURE.md](ARCHITECTURE.md) first: it maps every module and the build pipeline.

## Rules

- **Output purity.** Generated HTML has no `class`, no `style=`, and no `<script>` except `type="application/ld+json"`. `tests/e2e/test_purity.py` enforces it.
- **No markup in Python.** HTML, CSS, XML, YAML and text templates live in `templates/rynz/`, `themes/`, `data/`, `ci/` or `scaffold/`, never as strings in `.py` files.
- **One config schema.** New settings go into `config/schema.py`, with a default and a one-line help text.
- **Features are plugins.** A new feature is a module in `features/` with `NAME`, `enabled(config)` and `register(api)`.
- **Friendly errors.** Raise `RynzError` (or a subclass) with the file, line and key; never let a user see a traceback for their own mistake.
- **YAML is written with `yaml.safe_dump`.** Never build YAML with f-strings.
- **Nothing in `~`.** rynz writes only to the output folder and the site's `.rynz/` cache.
- **Code style.** Python 3.10+, type hints, short one-line comments, small single-purpose modules. `ruff` and `mypy` must pass.
- **Tests.** Every change comes with a test. If you change output on purpose, refresh the snapshots with `RYNZ_UPDATE_SNAPSHOTS=1 pytest tests/e2e` and review the diff.

## Docs

The rynz.de site is in `docs/` and is built by rynz. The config and CLI references are generated:

```bash
python scripts/gen_docs.py
rynz -C docs build --check --strict
```

## Releasing

Maintainers: see [RELEASING.md](RELEASING.md). Never bump the version in a pull request.
