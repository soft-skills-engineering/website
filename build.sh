#!/bin/bash
# Build the site once into _site/ and exit non-zero on any error.
# Use this to check a change. For a live-reloading server, use ./dev.sh.
# JEKYLL_ENV=production ./build.sh builds exactly as GitHub Pages does.

set -euo pipefail

cd "$(dirname "$0")"

# Sass reads files using the locale encoding; without UTF-8 it chokes on
# non-ASCII characters (e.g. curly quotes) in the stylesheets.
export LANG="${LANG:-en_US.UTF-8}"
export LC_ALL="${LC_ALL:-en_US.UTF-8}"

if ! command -v bundle >/dev/null; then
  echo "Can't find a bundle executable. Install Ruby 3.x (e.g. via rvm) and run 'gem install bundler'." >&2
  exit 1
fi

bundle check >/dev/null || bundle install

exec bundle exec jekyll build --strict_front_matter "$@"
