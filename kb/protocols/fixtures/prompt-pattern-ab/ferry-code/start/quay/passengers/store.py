"""People named on a booking: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.passengers.models import Passenger


class PassengerStore(Store):
    table = 'passengers'
    record = Passenger
    columns = ('full_name', 'booking_id', 'birth_year', 'needs_assistance', 'nationality', 'status', 'created')

    def by_booking_id(self, value):
        return self.rows('SELECT * FROM passengers WHERE booking_id = ? ORDER BY id', (value,))

    def count_by_booking_id(self):
        """Rows per booking id, the largest group first."""
        return database.query('SELECT booking_id, COUNT(*) AS number FROM passengers '
                              'GROUP BY booking_id ORDER BY number DESC, booking_id')

    def by_full_name(self, value):
        return self.rows('SELECT * FROM passengers WHERE full_name = ? ORDER BY id', (value,))

    def count_by_full_name(self):
        """Rows per full name, the largest group first."""
        return database.query('SELECT full_name, COUNT(*) AS number FROM passengers '
                              'GROUP BY full_name ORDER BY number DESC, full_name')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM passengers WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM passengers WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))

    def older_than(self, years):
        return self.rows("SELECT p.* FROM passengers p JOIN bookings b ON b.id = p.booking_id WHERE b.created < date('now', ?)",
                         (f'-{years} years',))


store = PassengerStore()
