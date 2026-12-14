#!/bin/bash
# Stamp a new build id, commit everything and push to GitHub Pages.
cd "$(dirname "$0")"
STAMP=$(date +%Y-%m-%d.%H%M)
sed -i '' "s/^const BUILD='[^']*';/const BUILD='$STAMP';/" index.html
git add -A && git commit -q -m "${1:-Update} ($STAMP)" && git push -q && echo "deployed build $STAMP"
