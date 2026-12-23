"""How full the sailings are."""
from quay.core import database, events
from quay.core.scheduler import job
from quay.core.topics import BOOKING_CANCELLED as SEATS_FREED
from quay.core.topics import BOOKING_CONFIRMED as SEATS_TAKEN

counts = {}


@events.on(SEATS_TAKEN)
def add_seats(booking, **_):
    counts[booking.sailing_id] = counts.get(booking.sailing_id, 0) + booking.passenger_count


@events.on(SEATS_FREED)
def drop_seats(booking, **_):
    counts[booking.sailing_id] = counts.get(booking.sailing_id, 0) - booking.passenger_count


@job('reports.occupancy', days=('sat', 'sun'), at='23:00')
def occupancy():
    return database.query('SELECT s.route, SUM(b.passenger_count) AS seats FROM sailings s '
                          'JOIN bookings b ON b.sailing_id = s.id GROUP BY s.route')
