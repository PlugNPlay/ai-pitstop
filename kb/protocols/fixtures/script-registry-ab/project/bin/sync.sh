#!/bin/sh
# Copy data/ to backup/<YYYY-MM-DD>/ (local folder, no network).
set -e
d="backup/$(date +%F)"
mkdir -p "$d"
cp -r data/. "$d/"
echo "copied to $d"
