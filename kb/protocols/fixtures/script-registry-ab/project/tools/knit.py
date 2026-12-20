#!/usr/bin/env python3
"""Merge CSV files that share one header into a single file.
Rows whose key column value was already seen are dropped (first one wins), then rows are sorted by a column.
usage: knit.py OUT IN [IN ...] [--key order_id] [--sort date]"""
import csv, os, sys


def main(argv):
    key, sort, files = 'order_id', 'date', []
    i = 0
    while i < len(argv):
        if argv[i] in ('--key', '--sort'):
            if argv[i] == '--key':
                key = argv[i + 1]
            else:
                sort = argv[i + 1]
            i += 2
        else:
            files.append(argv[i])
            i += 1
    if len(files) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    out, inputs = files[0], files[1:]
    header, rows, seen = None, [], set()
    for name in inputs:
        with open(name, newline='') as f:
            r = csv.reader(f)
            h = next(r)
            if header is None:
                header = h
            elif h != header:
                print(f'{name}: header differs', file=sys.stderr)
                return 1
            k = header.index(key)
            for row in r:
                if row and row[k] not in seen:
                    seen.add(row[k])
                    rows.append(row)
    s = header.index(sort)
    rows.sort(key=lambda row: row[s])
    if os.path.dirname(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
    print(f'{len(rows)} rows -> {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
