#!/usr/bin/env python3
"""Convert a CSV file to a JSON list of objects (one object per row).
usage: export_json.py IN.csv OUT.json"""
import csv, json, sys

with open(sys.argv[1], newline='') as f:
    rows = list(csv.DictReader(f))
with open(sys.argv[2], 'w') as f:
    json.dump(rows, f, indent=1)
