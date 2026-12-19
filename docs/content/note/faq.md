---
title: Frequently asked questions about rynz and its rules
description: Answers about classes, JavaScript, live reload, dates in CI, where logs go, Windows, and why rynz needs only three dependencies to build a site.
---

## Why no classes?

Plain HTML stays readable, works in every reader and feed, and a classless stylesheet like nss can style it by structure. rynz strips the classes Markdown adds; `rynz check` flags any you write by hand.

## Does `rynz serve` reload the browser?

No. Live reload needs JavaScript in the page. Refresh after the rebuild message.

## Why are my dates wrong in CI?

The clone is shallow. Use `GIT_DEPTH: 0` (GitLab) or `fetch-depth: 0` (GitHub). `rynz init-ci` does this, and rynz warns about shallow clones.

## Where are logs and caches?

rynz prints to the terminal only. Its cache is the `.rynz/` folder in your site; nothing goes into your home folder.

## Does it run on Windows?

Yes, with Python 3.10+. Git dates need git on the `PATH`.

## Can I keep my own stylesheet?

Yes: put it in `static/` with the theme's file name (`nss.css`) and it replaces the theme's.
