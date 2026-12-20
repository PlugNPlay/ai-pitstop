#!/usr/bin/env python3
"""Weekly revenue of one orders CSV: ISO week, number of orders, revenue in cents.
usage: report.py ORDERS.csv"""
import csv, datetime, sys
from collections import defaultdict

orders, revenue = defaultdict(int), defaultdict(int)
with open(sys.argv[1], newline='') as f:
    for row in csv.DictReader(f):
        wk = datetime.date.fromisoformat(row['date']).isocalendar()[1]
        orders[wk] += 1
        revenue[wk] += int(row['qty']) * int(row['price_cents'])
for wk in sorted(orders):
    print(f'week {wk}\t{orders[wk]}\t{revenue[wk]}')
