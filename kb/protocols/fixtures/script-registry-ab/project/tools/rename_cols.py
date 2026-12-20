#!/usr/bin/env python3
"""Rename header columns of a CSV file in place.
usage: rename_cols.py FILE OLD=NEW [OLD=NEW ...]"""
import csv, sys

name, pairs = sys.argv[1], dict(p.split('=', 1) for p in sys.argv[2:])
with open(name, newline='') as f:
    rows = list(csv.reader(f))
rows[0] = [pairs.get(c, c) for c in rows[0]]
with open(name, 'w', newline='') as f:
    csv.writer(f, lineterminator='\n').writerows(rows)
