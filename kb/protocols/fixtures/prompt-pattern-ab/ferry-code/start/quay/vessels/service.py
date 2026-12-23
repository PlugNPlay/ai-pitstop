"""The ships of the fleet: the rules."""
from quay.core import errors, events, settings, topics
from quay.vessels.store import store


def check_engine_hours(vessel):
    limit = settings.number('vessels.service_interval_hours')
    if vessel.engine_hours > limit:
        raise errors.ServiceDue(f'engine_hours {vessel.engine_hours} is above {limit}')


def dock(vessel_id):
    """in_service -> docked. Raises WrongStatus for vessels in any other status."""
    vessel = store.get(vessel_id)
    if vessel.status not in ('in_service',):
        raise errors.WrongStatus(f'vessel {vessel_id} is {vessel.status}')
    vessel.status = 'docked'
    store.save(vessel)
    events.publish(topics.VESSEL_DOCKED, vessel=vessel)
    return vessel


def dock_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(dock(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def return_to_service(vessel_id):
    """docked -> in_service. Raises WrongStatus for vessels in any other status."""
    vessel = store.get(vessel_id)
    if vessel.status not in ('docked',):
        raise errors.WrongStatus(f'vessel {vessel_id} is {vessel.status}')
    vessel.status = 'in_service'
    store.save(vessel)
    events.publish(topics.VESSEL_RETURNED, vessel=vessel)
    return vessel


def return_to_service_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(return_to_service(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def retire(vessel_id):
    """docked -> retired. Raises WrongStatus for vessels in any other status."""
    vessel = store.get(vessel_id)
    if vessel.status not in ('docked',):
        raise errors.WrongStatus(f'vessel {vessel_id} is {vessel.status}')
    vessel.status = 'retired'
    store.save(vessel)
    events.publish(topics.VESSEL_RETIRED, vessel=vessel)
    return vessel


def retire_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(retire(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out
