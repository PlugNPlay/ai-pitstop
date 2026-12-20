"""CSV helpers: read rows as dicts, write dicts with a fixed column order."""
import csv


def read_rows(name):
    with open(name, newline='') as f:
        return list(csv.DictReader(f))


def write_rows(name, rows, columns):
    with open(name, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
