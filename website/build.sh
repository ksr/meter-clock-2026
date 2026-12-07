#!/bin/sh
# build.sh - build the meter clock's project website (MkDocs + Material) from this repository's documents, and
#            optionally serve it.
#   ./build.sh          stage the documents, build into site/
#   ./build.sh serve    ... then serve it at http://127.0.0.1:8769 (Ctrl-C stops it; PORT=nnnn picks another port)
#   ./build.sh publish  build for publishing: mkdocs-publish.yml = mkdocs.yml + the site's address and the Google
#                       Analytics tag; previews leave the tag out, so looking at the site locally is not counted
# venv/, stage/ and site/ are rebuilt each time and not committed (website/.gitignore).
set -e
cd "$(dirname "$0")"
[ -x venv/bin/mkdocs ] || python3 -m venv venv
venv/bin/pip install -q --disable-pip-version-check -r requirements.txt   # quick when already installed
venv/bin/python stage.py
CONF=mkdocs.yml; [ "$1" = "publish" ] && CONF=mkdocs-publish.yml
STRICT=; [ "$1" = "publish" ] && STRICT=--strict   # a published build fails on any warning (a broken link, a missing page)
venv/bin/mkdocs build $STRICT -f "$CONF" > build.log 2>&1 || { cat build.log; echo "build.sh: mkdocs failed" >&2; exit 1; }
grep -E "WARNING|ERROR|hooks:|Documentation built" build.log || true
if [ "$1" = "publish" ]; then echo "built with $CONF (Google Analytics on)"; fi
if [ "$1" = "serve" ]; then cd site && exec python3 -m http.server "${PORT:-8769}" --bind 127.0.0.1; fi
exit 0
