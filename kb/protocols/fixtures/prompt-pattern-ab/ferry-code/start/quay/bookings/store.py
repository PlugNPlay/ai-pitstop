"""Bookings of passengers and their vehicles: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.bookings.models import Booking


class BookingStore(Store):
    table = 'bookings'
    record = Booking
    columns = ('reference', 'sailing_id', 'passenger_count', 'vehicle_kind', 'price', 'channel', 'status', 'created')

    def by_reference(self, value):
        return self.rows('SELECT * FROM bookings WHERE reference = ? ORDER BY id', (value,))

    def count_by_reference(self):
        """Rows per reference, the largest group first."""
        return database.query('SELECT reference, COUNT(*) AS number FROM bookings '
                              'GROUP BY reference ORDER BY number DESC, reference')

    def by_sailing_id(self, value):
        return self.rows('SELECT * FROM bookings WHERE sailing_id = ? ORDER BY id', (value,))

    def count_by_sailing_id(self):
        """Rows per sailing id, the largest group first."""
        return database.query('SELECT sailing_id, COUNT(*) AS number FROM bookings '
                              'GROUP BY sailing_id ORDER BY number DESC, sailing_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM bookings WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM bookings WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = BookingStore()
