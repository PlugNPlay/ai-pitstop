"""Seats and lane metres left on a sailing."""
from quay.core.errors import SailingFull as NoRoom
from quay.sailings.store import store


def has_room(sailing, seats, lane_metres):
    return sailing.free_seats >= seats and sailing.free_lane_metres >= lane_metres


def claim(sailing_id, seats, lane_metres):
    """Take seats and lane metres for a booking."""
    sailing = store.get(sailing_id)
    if not has_room(sailing, seats, lane_metres):
        raise NoRoom(f'sailing {sailing_id} has {sailing.free_seats} seats, {sailing.free_lane_metres} lane metres')
    store.take_room(sailing_id, seats, lane_metres)


def give_back(sailing_id, seats, lane_metres):
    store.take_room(sailing_id, -seats, -lane_metres)
