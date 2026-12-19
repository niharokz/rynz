# Releasing rynz to PyPI

Releases are published by GitLab CI when a version tag (`v2.1.0`) is pushed, using **PyPI Trusted Publishing**: GitLab proves to PyPI which project and pipeline is uploading, and PyPI hands out a token that expires in minutes. No PyPI token is stored anywhere.

---

## One-time setup

### 1. PyPI

1. Sign in at <https://pypi.org> (two-factor authentication must be on).
2. Open **Your projects → rynz → Manage → Publishing**.
3. Under **Add a new publisher**, choose **GitLab** and fill in:

   | Field | Value |
   |---|---|
   | Namespace | `niharokz` |
   | Project name | `rynz` |
   | Top-level pipeline file path | `.gitlab-ci.yml` |
   | Environment name | `pypi` |

4. Optional, for dry runs: do the same on <https://test.pypi.org> with environment `testpypi`.

### 2. GitLab project (gitlab.com/niharokz/rynz)

1. **Settings → Repository → Protected tags**: protect `v*`, allowed to create: Maintainers.
2. **Operate → Environments**: create `pypi` (and `testpypi` if you use it).
3. After the first successful trusted release: delete the old `PYPI_TOKEN` CI/CD variable (**Settings → CI/CD → Variables**) and revoke that token on PyPI (**Account settings → API tokens**).

---

## Every release

### 1. Prepare

- `src/rynz/__init__.py` has the version you are releasing (`__version__ = "2.1.0"`).
- `CHANGELOG.md` has a section `## [2.1.0] - YYYY-MM-DD` with today's date.

### 2. Check locally (naos-l)

Every log and temp file goes to `/tmp`.

```bash
cd /data/workspace/rynz
python -m venv /tmp/rynz-dev
. /tmp/rynz-dev/bin/activate
pip install -e ".[dev]"
ruff check src tests
mypy
pytest
python scripts/gen_docs.py
rynz -C docs build --check --strict --out /tmp/rynz-docs
rm -rf dist
python -m build
twine check dist/*
```

Smoke-test the wheel in a clean environment:

```bash
python -m venv /tmp/rynz-smoke
/tmp/rynz-smoke/bin/pip install dist/rynz-2.1.0-py3-none-any.whl
/tmp/rynz-smoke/bin/rynz --version
/tmp/rynz-smoke/bin/rynz new /tmp/rynz-smoke-site
/tmp/rynz-smoke/bin/rynz -C /tmp/rynz-smoke-site build --check
```

### 3. Optional dry run on TestPyPI

Push a release-candidate tag; the `publish-test` job uploads it to TestPyPI only:

```bash
git tag -a v2.1.0rc1 -m "rynz 2.1.0rc1"
git push origin v2.1.0rc1
```

That needs the version in `__init__.py` to be `2.1.0rc1` at that commit, because the tag must match it.

### 4. Commit, push, tag

```bash
git add -A
git commit -m "rynz 2.1.0"
git push origin master
```

Wait until the master pipeline is green, then:

```bash
git tag -a v2.1.0 -m "rynz 2.1.0"
git push origin v2.1.0
```

The tag pipeline runs lint → test → docs → build → publish. The publish job:

1. checks that the tag (`v2.1.0`) matches `rynz.__version__` and stops if it doesn't,
2. gets a GitLab OIDC token for the audience `pypi`,
3. exchanges it at `https://pypi.org/_/oidc/mint-token` for a short-lived upload token,
4. uploads `dist/*` with twine.

### 5. Verify

```bash
python -m venv /tmp/rynz-verify
/tmp/rynz-verify/bin/pip install --no-cache-dir "rynz==2.1.0"
/tmp/rynz-verify/bin/rynz --version
```

Check <https://pypi.org/project/rynz/> shows 2.1.0 and the README renders.

### 6. After the release

- Create a GitLab release from the tag with the changelog section (**Deploy → Releases → New release**).
- On nimory: `git pull`, then `pip install -U rynz` in the `pywork` venv.
- Sites pin `rynz>=2.1,<2.2` in their CI.

---

## If something goes wrong

- **Tag and version don't match**: the publish job stops before uploading. Delete the tag (`git tag -d v2.1.0 && git push origin :refs/tags/v2.1.0`), fix, tag again.
- **"invalid-publisher" from PyPI**: the publisher form doesn't match exactly (namespace, project, file path, environment). Fix it on PyPI and re-run the job.
- **A bad release is on PyPI**: a version can never be uploaded twice. *Yank* it on PyPI (**Manage → Releases → Options → Yank**) so `pip` skips it, then release a fixed version when you decide to.
- **CI is down**: create a project-scoped API token on PyPI and upload by hand without saving the token to disk:

  ```bash
  export TWINE_USERNAME=__token__
  read -rs TWINE_PASSWORD
  export TWINE_PASSWORD
  twine upload dist/*
  unset TWINE_PASSWORD
  ```

  Revoke that token afterwards.
