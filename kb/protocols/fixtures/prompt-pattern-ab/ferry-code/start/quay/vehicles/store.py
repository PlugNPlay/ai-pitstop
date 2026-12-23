"""Vehicles on the car deck: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.vehicles.models import Vehicle


class VehicleStore(Store):
    table = 'vehicles'
    record = Vehicle
    columns = ('plate', 'kind', 'length_m', 'height_m', 'booking_id', 'status', 'created')

    def by_plate(self, value):
        return self.rows('SELECT * FROM vehicles WHERE plate = ? ORDER BY id', (value,))

    def count_by_plate(self):
        """Rows per plate, the largest group first."""
        return database.query('SELECT plate, COUNT(*) AS number FROM vehicles '
                              'GROUP BY plate ORDER BY number DESC, plate')

    def by_booking_id(self, value):
        return self.rows('SELECT * FROM vehicles WHERE booking_id = ? ORDER BY id', (value,))

    def count_by_booking_id(self):
        """Rows per booking id, the largest group first."""
        return database.query('SELECT booking_id, COUNT(*) AS number FROM vehicles '
                              'GROUP BY booking_id ORDER BY number DESC, booking_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM vehicles WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM vehicles WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = VehicleStore()
