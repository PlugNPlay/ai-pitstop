"""Bookings of passengers and their vehicles: the rules."""
from datetime import date

from quay.bookings.store import store
from quay.core import errors, events, settings, topics
from quay.fares import cancellation
from quay.fares.rounding import round_fare
from quay.fares.seasons import season_factor
from quay.sailings import capacity


def check_party_size(booking):
    limit = settings.number('bookings.max_passengers')
    if booking.passenger_count > limit:
        raise errors.TooMany(f'passenger_count {booking.passenger_count} is above {limit}')


def confirm(booking_id):
    """draft -> confirmed. Raises WrongStatus for bookings in any other status."""
    booking = store.get(booking_id)
    if booking.status not in ('draft',):
        raise errors.WrongStatus(f'booking {booking_id} is {booking.status}')
    booking.status = 'confirmed'
    store.save(booking)
    events.publish(topics.BOOKING_CONFIRMED, booking=booking)
    return booking


def confirm_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(confirm(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def change(booking_id):
    """confirmed or changed -> changed. Raises WrongStatus for bookings in any other status."""
    booking = store.get(booking_id)
    if booking.status not in ('confirmed', 'changed'):
        raise errors.WrongStatus(f'booking {booking_id} is {booking.status}')
    booking.status = 'changed'
    store.save(booking)
    events.publish(topics.BOOKING_CHANGED, booking=booking)
    return booking


def change_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(change(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def price(base, passenger_count, departure):
    """Price of the passengers on a booking, without the vehicle."""
    return round_fare(base * passenger_count * season_factor(date.fromisoformat(departure)))


def place(booking, lane_metres):
    """Take the room on the sailing, then store the booking."""
    check_party_size(booking)
    capacity.claim(booking.sailing_id, booking.passenger_count, lane_metres)
    return store.save(booking)


def cancel(booking_id, hours_left, departure):
    booking = store.get(booking_id)
    if booking.status not in ('confirmed', 'changed'):
        raise errors.WrongStatus(f'booking {booking_id} is {booking.status}')
    kept = cancellation.kept_percent(booking.vehicle_kind, hours_left, date.fromisoformat(departure))
    booking.status = 'cancelled'
    store.save(booking)
    events.publish(topics.BOOKING_CANCELLED, booking=booking, kept_percent=kept)
    return booking
