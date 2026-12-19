---
title: IndexNow and rynz ping for Bing and other engines
description: How rynz writes your IndexNow key file and how rynz ping tells Bing, Yandex and others which URLs changed, without ever failing a CI job.
---

```yaml
indexnow:
  enabled: true
  key: 5e1e0794f9aec601f786cc76103adfd2
```

The build writes `/<key>.txt`. After deploying:

```bash
rynz ping                    # URLs whose sitemap lastmod changed since the last ping
rynz ping --since HEAD~1     # pages whose files changed since a commit
rynz ping --all              # every URL in the sitemap
rynz ping --dry-run          # just print them
rynz ping --wait 90          # let the host publish first
```

In GitLab CI, `rynz ping` uses `$CI_COMMIT_BEFORE_SHA` automatically, so only the pages changed by the push are sent. Network errors print a warning and exit 0: a ping never fails a pipeline.
