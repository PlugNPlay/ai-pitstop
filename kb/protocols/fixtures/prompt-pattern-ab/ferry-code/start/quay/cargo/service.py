"""Unaccompanied freight: the rules."""
from quay.cargo.store import store
from quay.core import errors, events, settings, topics
from quay.fares.rounding import round_fare


def check_weight(consignment):
    limit = settings.number('cargo.max_weight_kg')
    if consignment.weight_kg > limit:
        raise errors.TooLarge(f'weight_kg {consignment.weight_kg} is above {limit}')


def check_value(consignment):
    limit = settings.number('cargo.max_declared_value')
    if consignment.declared_value > limit:
        raise errors.NeedsInsurance(f'declared_value {consignment.declared_value} is above {limit}')


def accept(consignment_id):
    """offered -> accepted. Raises WrongStatus for cargo in any other status."""
    consignment = store.get(consignment_id)
    if consignment.status not in ('offered',):
        raise errors.WrongStatus(f'consignment {consignment_id} is {consignment.status}')
    consignment.status = 'accepted'
    store.save(consignment)
    events.publish(topics.CONSIGNMENT_ACCEPTED, consignment=consignment)
    return consignment


def accept_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(accept(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def stow(consignment_id):
    """accepted -> stowed. Raises WrongStatus for cargo in any other status."""
    consignment = store.get(consignment_id)
    if consignment.status not in ('accepted',):
        raise errors.WrongStatus(f'consignment {consignment_id} is {consignment.status}')
    consignment.status = 'stowed'
    store.save(consignment)
    events.publish(topics.CONSIGNMENT_STOWED, consignment=consignment)
    return consignment


def stow_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(stow(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def refuse(consignment_id):
    """offered -> refused. Raises WrongStatus for cargo in any other status."""
    consignment = store.get(consignment_id)
    if consignment.status not in ('offered',):
        raise errors.WrongStatus(f'consignment {consignment_id} is {consignment.status}')
    consignment.status = 'refused'
    store.save(consignment)
    events.publish(topics.CONSIGNMENT_REFUSED, consignment=consignment)
    return consignment


def refuse_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(refuse(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def quote(consignment, per_tonne):
    """Freight charge with the surcharge for dangerous goods."""
    charge = consignment.weight_kg / 1000 * per_tonne
    if consignment.hazard_class:
        charge *= 1 + settings.number('cargo.hazard_surcharge')
    return round_fare(charge, mode='up')
