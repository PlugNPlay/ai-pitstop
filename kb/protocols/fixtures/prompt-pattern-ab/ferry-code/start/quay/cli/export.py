"""Writes a whole table as CSV: `python3 -m quay.cli.export bookings`."""
import sys
from dataclasses import asdict

from quay.bookings.store import store as bookings
from quay.incidents.store import store as incidents
from quay.passengers.store import store as passengers
from quay.reports.table import as_csv

STORES = {'bookings': bookings, 'incidents': incidents, 'passengers': passengers}


def pages(name):
    number = 0
    while rows := STORES[name].page(number):
        yield from rows
        number += 1


if __name__ == '__main__':
    print(as_csv([asdict(row) for row in pages(sys.argv[1])]))
