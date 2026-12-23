"""Reads the export of the old back office."""
import csv

from quay.bookings.models import Booking
from quay.bookings.store import store
from quay.legacy.fees import cancellation_fee
from quay.legacy.signals import fire


def import_file(path):
    with open(path, encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            booking = store.save(Booking(reference=row['ref'], price=float(row['price']), vehicle_kind=row['kind'], status=row['status']))
            if row['status'] == 'cancelled':
                fire('booking.cancelled', booking.reference, row['mail'])
                yield booking, cancellation_fee(row['kind'], booking.price, int(row['hours']))
            else:
                yield booking, 0
