"""Offers for groups and residents."""
from quay.fares.rounding import round_down, round_fare

RESIDENT_SHARE = 0.75
GROUP_STEPS = ((40, 0.8), (20, 0.88), (10, 0.95))


def resident_price(price):
    return round_down(price * RESIDENT_SHARE)


def group_price(price, people):
    share = next((share for least, share in GROUP_STEPS if people >= least), 1)
    return round_fare(price * people * share, mode='nearest')
