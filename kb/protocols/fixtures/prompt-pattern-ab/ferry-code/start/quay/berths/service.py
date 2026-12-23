"""Berths in the ports: the rules."""
from quay.berths.store import store
from quay.core import errors, events, settings, topics


def reserve(berth_id):
    """free -> reserved. Raises WrongStatus for berths in any other status."""
    berth = store.get(berth_id)
    if berth.status not in ('free',):
        raise errors.WrongStatus(f'berth {berth_id} is {berth.status}')
    berth.status = 'reserved'
    store.save(berth)
    events.publish(topics.BERTH_RESERVED, berth=berth)
    return berth


def reserve_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(reserve(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def occupy(berth_id):
    """reserved -> occupied. Raises WrongStatus for berths in any other status."""
    berth = store.get(berth_id)
    if berth.status not in ('reserved',):
        raise errors.WrongStatus(f'berth {berth_id} is {berth.status}')
    berth.status = 'occupied'
    store.save(berth)
    events.publish(topics.BERTH_OCCUPIED, berth=berth)
    return berth


def occupy_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(occupy(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def leave(berth_id):
    """occupied -> free. Raises WrongStatus for berths in any other status."""
    berth = store.get(berth_id)
    if berth.status not in ('occupied',):
        raise errors.WrongStatus(f'berth {berth_id} is {berth.status}')
    berth.status = 'free'
    store.save(berth)
    events.publish(topics.BERTH_LEFT, berth=berth)
    return berth


def leave_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(leave(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def close(berth_id):
    """free -> closed. Raises WrongStatus for berths in any other status."""
    berth = store.get(berth_id)
    if berth.status not in ('free',):
        raise errors.WrongStatus(f'berth {berth_id} is {berth.status}')
    berth.status = 'closed'
    store.save(berth)
    events.publish(topics.BERTH_CLOSED, berth=berth)
    return berth


def close_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(close(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def next_free_minute(berth, arrival_minute):
    """Minute from which another vessel can come alongside."""
    return arrival_minute + berth.turnaround_minutes + settings.number('berths.clearance_minutes')
