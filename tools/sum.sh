#!/bin/sh
# One number for everything in a folder: the names of all files, and what is in them.
set -eu
cd "$1"
find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -d ' ' -f 1
