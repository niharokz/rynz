---
title: Deploying a rynz site to GitLab, GitHub or a server
description: The deploy files rynz init-ci writes for GitLab Pages, GitHub Pages, Cloudflare Pages and rsync, and what hosting.target changes in the build.
---

```bash
rynz init-ci gitlab        # .gitlab-ci.yml: build, check, Pages, then rynz ping
rynz init-ci github        # .github/workflows/pages.yml
rynz init-ci cloudflare    # GitLab CI that deploys to Cloudflare Pages with wrangler
rynz init-ci rsync         # deploy.sh user@host:/path
```

The GitLab `indexnow` job reuses the `pages` job's `public/` artifact and only runs `rynz ping`, without rebuilding.

Each one clones the full git history (for dates), installs `rynz[images]`, runs `rynz build --check` and deploys `public/`.

## hosting.target

| Target | Writes |
|---|---|
| `none` (default) | HTML redirect pages for `aliases` |
| `gitlab-pages` | `_redirects` |
| `cloudflare-pages`, `netlify` | `_redirects` and `_headers`: one-year immutable cache for fingerprinted CSS, `nosniff`, a referrer policy and a strict CSP with `script-src 'none'` (`hosting.csp`) |

GitLab Pages ignores `_headers`; set caching in your CDN (for example a Cloudflare cache rule) instead.
