"""Departures of the timetable: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.sailings.models import Sailing


class SailingStore(Store):
    table = 'sailings'
    record = Sailing
    columns = ('route', 'vessel_id', 'departure', 'free_lane_metres', 'free_seats', 'delay_minutes', 'status', 'created')

    def by_route(self, value):
        return self.rows('SELECT * FROM sailings WHERE route = ? ORDER BY id', (value,))

    def count_by_route(self):
        """Rows per route, the largest group first."""
        return database.query('SELECT route, COUNT(*) AS number FROM sailings '
                              'GROUP BY route ORDER BY number DESC, route')

    def by_vessel_id(self, value):
        return self.rows('SELECT * FROM sailings WHERE vessel_id = ? ORDER BY id', (value,))

    def count_by_vessel_id(self):
        """Rows per vessel id, the largest group first."""
        return database.query('SELECT vessel_id, COUNT(*) AS number FROM sailings '
                              'GROUP BY vessel_id ORDER BY number DESC, vessel_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM sailings WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM sailings WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))

    def take_room(self, sailing_id, seats, lane_metres):
        self.change('UPDATE sailings SET free_seats = free_seats - ?, free_lane_metres = free_lane_metres - ? WHERE id = ?',
                    (seats, lane_metres, sailing_id))


store = SailingStore()
