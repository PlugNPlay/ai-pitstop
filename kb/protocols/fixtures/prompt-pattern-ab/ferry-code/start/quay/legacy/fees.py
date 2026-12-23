"""Fees of the old back office, for bookings before the new price list."""
import math

FEES = {'car': 50, 'van': 60, 'campervan': 75, 'coach': 100}


def round_up(amount):
    return math.ceil(amount * 2) / 2


def cancellation_fee(kind, price, hours):
    return round_up(price * FEES.get(kind, 25) / 100) if hours < 48 else 0
