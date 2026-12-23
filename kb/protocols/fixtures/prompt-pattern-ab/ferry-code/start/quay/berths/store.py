"""Berths in the ports: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.berths.models import Berth


class BerthStore(Store):
    table = 'berths'
    record = Berth
    columns = ('code', 'port', 'length_m', 'turnaround_minutes', 'vessel_id', 'status', 'created')

    def by_port(self, value):
        return self.rows('SELECT * FROM berths WHERE port = ? ORDER BY id', (value,))

    def count_by_port(self):
        """Rows per port, the largest group first."""
        return database.query('SELECT port, COUNT(*) AS number FROM berths '
                              'GROUP BY port ORDER BY number DESC, port')

    def by_vessel_id(self, value):
        return self.rows('SELECT * FROM berths WHERE vessel_id = ? ORDER BY id', (value,))

    def count_by_vessel_id(self):
        """Rows per vessel id, the largest group first."""
        return database.query('SELECT vessel_id, COUNT(*) AS number FROM berths '
                              'GROUP BY vessel_id ORDER BY number DESC, vessel_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM berths WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM berths WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = BerthStore()
