# Soft Skills Engineering

## Publishing an Episode

One script generates the Jekyll page using info from Trello, uploads the mp3 file to the server, and makes a Github pull request:

```bash
cd scripts
./upload path/to/episode/XXX.mp3
```

* Review the mp3 listed in the Jekyll post by copying/pasting the URL into a browser (it looks like `https://dts.podtrac.com/redirect.mp3/download.softskills.audio/sse-XXX.mp3`). Make sure it's fully uploaded by listening to the very end.
* Merge the pull request, the episode will go live in the feed automatically within a few minutes (GitHub Pages rebuilds the site on merge): http://softskills.audio/feed.xml

## Auto-publish cron job

We have a script that you can run via cron job every Monday morning to do this automatically:

```
scripts/cron-auto-publish
```

There are instructions in that file for setting up the cron job.

## Running the Web Site Locally

Needs Ruby 3.x and Bundler (e.g. `rvm install 3.4.1 && gem install bundler`).

```
./dev.sh      # serve at http://localhost:4000 with live reload
./build.sh    # one-shot build, fails on errors
```

## AI agents

See `AGENTS.md` (also loaded via `CLAUDE.md`) for repo conventions and gotchas.
