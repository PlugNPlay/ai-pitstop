"""Prices end on ten cents."""
import math
from functools import partial

STEP = 0.1


def round_fare(amount, mode='nearest'):
    steps = round(amount / STEP, 6)
    if mode == 'up':
        steps = math.ceil(steps)
    elif mode == 'down':
        steps = math.floor(steps)
    return round(round(steps) * STEP, 2)


round_up = partial(round_fare, mode='up')
round_down = partial(round_fare, mode='down')
