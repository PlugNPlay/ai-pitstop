"""Departures of the timetable: the rules."""
from quay.core import errors, events, settings, topics
from quay.core.scheduler import job
from quay.sailings.store import store


def check_delay(sailing):
    limit = settings.number('sailings.max_delay_minutes')
    if sailing.delay_minutes > limit:
        raise errors.TooLate(f'delay_minutes {sailing.delay_minutes} is above {limit}')


def open_sales(sailing_id):
    """planned -> open. Raises WrongStatus for sailings in any other status."""
    sailing = store.get(sailing_id)
    if sailing.status not in ('planned',):
        raise errors.WrongStatus(f'sailing {sailing_id} is {sailing.status}')
    sailing.status = 'open'
    store.save(sailing)
    events.publish(topics.SAILING_OPENED, sailing=sailing)
    return sailing


def open_sales_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(open_sales(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def depart(sailing_id):
    """open -> departed. Raises WrongStatus for sailings in any other status."""
    sailing = store.get(sailing_id)
    if sailing.status not in ('open',):
        raise errors.WrongStatus(f'sailing {sailing_id} is {sailing.status}')
    sailing.status = 'departed'
    store.save(sailing)
    events.publish(topics.SAILING_DEPARTED, sailing=sailing)
    return sailing


def depart_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(depart(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def cancel(sailing_id):
    """planned or open -> cancelled. Raises WrongStatus for sailings in any other status."""
    sailing = store.get(sailing_id)
    if sailing.status not in ('planned', 'open'):
        raise errors.WrongStatus(f'sailing {sailing_id} is {sailing.status}')
    sailing.status = 'cancelled'
    store.save(sailing)
    events.publish(topics.SAILING_CANCELLED, sailing=sailing)
    return sailing


def cancel_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(cancel(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


@job('sailings.publish_timetable', days='thu', at='06:00')
def publish_timetable():
    weeks = settings.number('sailings.timetable_weeks')
    return [sailing for sailing in store.recent(weeks * 7) if sailing.status == 'planned']


@events.on(topics.VESSEL_DOCKED)
def flag_sailings(vessel, **_):
    return store.by_vessel_id(vessel.id)
