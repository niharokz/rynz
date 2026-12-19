---
title: "rynz 2.1 — every site script is now a config switch"
description: "rynz 2.1 rebuilds the generator: a new config, a class-free highlighter, a rules engine, OG cards, llms.txt, IndexNow and Gemini built in."
type: post
tags: [release]
created: 2026-12-19
---

rynz 2.1 is a fresh build of the generator. The goal: a site repository with zero Python files.

- One `rynz.yml` with validation that names the line and key.
- Posts are `type: post`; dates come from git.
- Code is highlighted without classes or styles.
- `rynz check` catches what webmaster tools used to: titles, descriptions, links, markup, weight.
- llms.txt, IndexNow, Gemini, security.txt, social cards and WebP images are switches.
- `rynz migrate` upgrades a 2.0 site in one step.

Read the [migration guide](/migrating) or the [changelog](/changelog).
