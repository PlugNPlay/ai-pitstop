#!/usr/bin/env python3
"""Print the first N rows of a CSV file as aligned columns.
usage: peek.py FILE [N=5]"""
import csv, sys

name = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
with open(name, newline='') as f:
    rows = [row for _, row in zip(range(n + 1), csv.reader(f))]
widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
for r in rows:
    print('  '.join(c.ljust(w) for c, w in zip(r, widths)))
