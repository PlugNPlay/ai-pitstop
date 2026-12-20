#!/usr/bin/env python3
"""Count rows per value of one column of a CSV file, most frequent first.
usage: tally.py FILE COLUMN"""
import csv, sys
from collections import Counter

with open(sys.argv[1], newline='') as f:
    counts = Counter(row[sys.argv[2]] for row in csv.DictReader(f))
for value, n in counts.most_common():
    print(f'{n}\t{value}')
