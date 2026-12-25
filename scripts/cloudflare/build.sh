#!/usr/bin/env bash
# Builds the site for Cloudflare Pages (see README.md here). Copies the public files to dist/ and adds the headers.
set -euo pipefail
cd "$(dirname "$0")/../.."
rm -rf dist && mkdir dist
# git archive takes tracked files only; the exclusions are the same as .vercelignore
excludes=()
while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  excludes+=("--exclude=${line%/}")
done < .vercelignore
git archive HEAD | tar -x -C dist "${excludes[@]}"
rm -f dist/vercel.json dist/.vercelignore dist/.gitignore
cp scripts/cloudflare/_headers dist/_headers
