#!/bin/sh
# Remove temporary files: out/*.tmp and Python caches.
rm -f out/*.tmp
find . -name __pycache__ -type d -prune -exec rm -rf {} +
