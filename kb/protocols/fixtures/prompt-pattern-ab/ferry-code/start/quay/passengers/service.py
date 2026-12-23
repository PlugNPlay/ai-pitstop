"""People named on a booking: the rules."""
from quay.core import errors, events, topics
from quay.passengers.store import store


def board(passenger_id):
    """listed -> boarded. Raises WrongStatus for passengers in any other status."""
    passenger = store.get(passenger_id)
    if passenger.status not in ('listed',):
        raise errors.WrongStatus(f'passenger {passenger_id} is {passenger.status}')
    passenger.status = 'boarded'
    store.save(passenger)
    events.publish(topics.PASSENGER_BOARDED, passenger=passenger)
    return passenger


def board_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(board(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def mark_no_show(passenger_id):
    """listed -> no_show. Raises WrongStatus for passengers in any other status."""
    passenger = store.get(passenger_id)
    if passenger.status not in ('listed',):
        raise errors.WrongStatus(f'passenger {passenger_id} is {passenger.status}')
    passenger.status = 'no_show'
    store.save(passenger)
    events.publish(topics.PASSENGER_MISSED, passenger=passenger)
    return passenger


def mark_no_show_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(mark_no_show(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def forget(passenger):
    """Remove the personal data of a passenger, keep the row for the statistics."""
    passenger.full_name = ''
    passenger.nationality = ''
    return store.save(passenger)
