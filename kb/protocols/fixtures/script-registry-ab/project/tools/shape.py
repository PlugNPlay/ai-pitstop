#!/usr/bin/env python3
"""Print rows x columns for each CSV file given (header not counted).
usage: shape.py FILE [FILE ...]"""
import csv, sys

for name in sys.argv[1:]:
    with open(name, newline='') as f:
        rows = list(csv.reader(f))
    print(f'{name}: {len(rows) - 1} x {len(rows[0]) if rows else 0}')
