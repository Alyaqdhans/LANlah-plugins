#!/bin/sh
# Runs a command that needs the key of the list, and leaves nothing of it behind. KEYS stands for
# the folder where it is meanwhile.
set -eu
keys=$(mktemp -d)
trap 'rm -rf "$keys"' EXIT
mkdir "$keys/plugins"
printf '%s' "$LIST_KEY" | base64 --decode > "$keys/plugins/author.key"
unset LIST_KEY
for word; do
  shift
  [ "$word" = KEYS ] && word=$keys
  set -- "$@" "$word"
done
"$@"
