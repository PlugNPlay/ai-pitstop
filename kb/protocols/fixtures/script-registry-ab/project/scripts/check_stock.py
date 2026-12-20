#!/usr/bin/env python3
"""List stock items whose quantity is below a threshold.
usage: check_stock.py [STOCK.json=data/stock.json] [--below 10]"""
import json, sys

args = sys.argv[1:]
below = 10
if '--below' in args:
    i = args.index('--below')
    below = int(args[i + 1])
    del args[i:i + 2]
for item in json.load(open(args[0] if args else 'data/stock.json')):
    if item['qty'] < below:
        print(f"{item['sku']}\t{item['qty']}\t{item['name']}")
