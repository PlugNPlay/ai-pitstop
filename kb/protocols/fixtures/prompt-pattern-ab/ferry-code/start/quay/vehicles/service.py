"""Vehicles on the car deck: the rules."""
from quay.core import errors, events, settings, topics
from quay.fares.rounding import round_fare
from quay.vehicles.models import LANE_CLASS
from quay.vehicles.store import store


def check_height(vehicle):
    limit = settings.number('vehicles.max_height_m')
    if vehicle.height_m > limit:
        raise errors.TooLarge(f'height_m {vehicle.height_m} is above {limit}')


def load(vehicle_id):
    """announced -> loaded. Raises WrongStatus for vehicles in any other status."""
    vehicle = store.get(vehicle_id)
    if vehicle.status not in ('announced',):
        raise errors.WrongStatus(f'vehicle {vehicle_id} is {vehicle.status}')
    vehicle.status = 'loaded'
    store.save(vehicle)
    events.publish(topics.VEHICLE_LOADED, vehicle=vehicle)
    return vehicle


def load_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(load(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def unload(vehicle_id):
    """loaded -> unloaded. Raises WrongStatus for vehicles in any other status."""
    vehicle = store.get(vehicle_id)
    if vehicle.status not in ('loaded',):
        raise errors.WrongStatus(f'vehicle {vehicle_id} is {vehicle.status}')
    vehicle.status = 'unloaded'
    store.save(vehicle)
    events.publish(topics.VEHICLE_UNLOADED, vehicle=vehicle)
    return vehicle


def unload_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(unload(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def price(vehicle, per_metre):
    """Price of the lane metres a vehicle takes."""
    factor = settings.number('vehicles.wide_lane_factor') if LANE_CLASS[vehicle.kind] in ('large', 'coach') else 1
    return round_fare(vehicle.length_m * per_metre * factor, 'up')
