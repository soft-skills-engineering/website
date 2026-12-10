# AGENTS.md

Guide for AI coding agents working in this repo. Humans: see `README.md`.

## What this is

The website and podcast RSS feed for **Soft Skills Engineering** (https://softskills.audio), a weekly advice podcast. It is a Jekyll 3 site built and hosted by **GitHub Pages** from the `gh-pages` branch (the default branch — there is no `main`). Pushing/merging to `gh-pages` deploys to production, including `feed.xml`, which podcast apps poll. Treat a broken build or malformed feed as a production outage.

## Commands

| Task | Command |
|---|---|
| Serve locally (live reload, http://localhost:4000) | `./dev.sh` (`PORT=4001 ./dev.sh` for another port) |
| One-shot build to check for errors | `./build.sh` |
| Production-mode build (what GitHub Pages runs) | `JEKYLL_ENV=production ./build.sh` |

- Ruby 3.x + Bundler. Gems come from the `github-pages` gem (pins Jekyll 3.10 and every plugin to what GitHub Pages runs). Don't add gems or plugins GitHub Pages doesn't support — they work locally and silently fail in production.
- Both scripts set a UTF-8 locale. Without it, Sass dies with `Invalid US-ASCII character` on non-ASCII characters in `_sass/`. If you run `bundle exec jekyll ...` directly, prefix `LANG=en_US.UTF-8`.
- A full build takes ~15–20 s (500+ episodes). There are no tests; "it builds and the page looks right" is the check.
- `./dev.sh` runs in the foreground until killed. Start it as a background process. If port 4000 is busy, a dev server is probably already running — reuse it.
- `./dev.sh` uses `--incremental`, which only tracks changes to pages, includes and layouts. After changing `_config.yml` (never hot-reloaded), `_data/`, or anything else a page reads indirectly, restart it — or run `./build.sh` to check.

## Layout

```
_config.yml          Site settings, plugins, collections, `exclude` list
_posts/              One markdown file per episode (527+). Mostly generated — see below
_data/topics.yml     Topic hub definitions (keyword-matched against episode titles)
topics/*.html        One stub page per topic hub; content comes from _data/topics.yml
_layouts/            default, post (episode page), page, subpage, topic
_includes/           head.html (analytics), seo.html (meta/JSON-LD), audio_player, related_episodes, ...
_sass/ + css/main.scss   Styles; main.scss imports the _sass partials
feed.xml             Podcast RSS feed (iTunes tags). Edit with extreme care
search.html          Client-side search; inlines every post's content into JS
llms.txt             Liquid-rendered summary of the site for LLMs
scripts/             Python/bash publishing tooling. Excluded from the build
_site/               Build output. Gitignored; never edit
```

## Episodes (`_posts/`)

Filename: `YYYY-MM-DD-episode-NNN-<slugified-title>.md`. Front matter:

```yaml
layout: post
title: "Episode 526: <question 1 summary> and <question 2 summary>"
date: 2026-08-17 05:00:00 -0700
guid: af1c9bf8-...          # NEVER change: podcast apps key episodes on it
duration: "32:38"
length: 32147496            # mp3 size in bytes (RSS enclosure)
file: "https://dts.podtrac.com/redirect.mp3/download.softskills.audio/sse-526.mp3"
categories: episode
```

The body is "In this episode, Dave and Jamison answer these questions:" followed by a numbered list of the listener questions.

- New episodes are created by `scripts/upload` (pulls title/questions from Trello, uploads the mp3, opens a PR). Don't hand-create them unless asked.
- Don't change `guid`, `file`, `length`, `date` or the permalink of published episodes. That would duplicate or break episodes in listeners' apps, or break inbound links.
- `--future` is on in dev, so scheduled (future-dated) episodes show locally but not in production until their date.

## Conventions and gotchas

- **Analytics:** PostHog only (`site.posthog_api_key`, US Cloud), loaded in `_includes/head.html`. It loads only when `jekyll.environment == "production"`, so local browsing doesn't pollute the data. The project key is public by design.
- **New top-level files get published.** Jekyll copies every non-excluded file into `_site`. Add repo-only files (docs, scripts) to `exclude:` in `_config.yml`.
- **Keep `search.html` and `feed.xml` small.** Both iterate over every post, and `search.html` inlines every post's content into the page. Don't add large content to episode bodies.
- **Topic hubs:** to add one, add an entry to `_data/topics.yml` and a matching `topics/<slug>.html` stub (copy an existing one). Read the comment at the top of `topics.yml` about keyword stems.
- **Secrets:** `scripts/*-auth.json` hold real credentials and are gitignored. Only the `*.json.template` files are committed. Never commit or print the real ones.
- **SEO matters** to this site (see `_includes/seo.html`, `llms.txt`, `robots.txt`, `sitemap`). Don't remove meta tags, structured data or redirects (`redirect_from`) without a reason.
- Liquid is Jekyll 3 / Liquid 4: no `where_exp` tricks newer than that, no Jekyll 4 features.

## Scripts (`scripts/`)

Python 3 with a local `venv` (`pip install -r requirements.txt`) plus `ffmpeg` and `mp3info`. They talk to real services (Trello, GitHub, S3/AWS, Patreon, Slack). **Don't run them unless the user asks** — most have side effects such as uploads, PRs, posts or emails.

- `upload` — publish a new episode (see `README.md`). Before uploading it checks channel balance, normalizes loudness and runs the audio QA checks below
- `normalize-audio-volume`, `check-normalized-audio-volume`, `check-audio-channel-balance`, `audio-qa/` — local audio processing and QA (no network side effects, but slow; the transcript check downloads a ~500 MB Whisper model on first run)
- `cron-auto-publish`, `daily-jobs.sh` — run from cron on a host machine
- `trello-*`, `patreon-*` — integrations

## Git

- Work on `gh-pages`, or on a branch with a PR into `gh-pages` for anything non-trivial.
- Commit only when asked. Stage specific files; never `_site/`, `.jekyll-metadata`, `venv/` or `*-auth.json`.
