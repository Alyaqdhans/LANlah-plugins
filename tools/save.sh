#!/bin/sh
# Adds what has changed in checked/ to the list. Others may do the same at this moment.
set -eu
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add checked
if git diff --cached --quiet; then exit; fi
git commit --quiet --message "$1"
for pause in 1 2 4 8 16 32; do
  git pull --rebase --quiet
  if git push --quiet; then exit; fi
  sleep "$pause"
done
exit 1
