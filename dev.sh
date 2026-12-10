#!/bin/bash
# Serve the site locally with live reload.
# Usage: ./dev.sh [extra jekyll serve args]   (PORT=4001 ./dev.sh to change port)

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

# Only run the (slow) install when gems are actually missing.
bundle check >/dev/null || bundle install

rm -rf _site
exec bundle exec jekyll serve \
  --watch \
  --incremental \
  --future \
  --livereload \
  --host localhost \
  --port "${PORT:-4000}" \
  "$@"
