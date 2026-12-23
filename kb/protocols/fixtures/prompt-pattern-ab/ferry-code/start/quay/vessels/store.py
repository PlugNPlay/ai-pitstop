"""The ships of the fleet: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.vessels.models import Vessel


class VesselStore(Store):
    table = 'vessels'
    record = Vessel
    columns = ('name', 'lane_metres', 'seats', 'built', 'engine_hours', 'status', 'created')

    def by_name(self, value):
        return self.rows('SELECT * FROM vessels WHERE name = ? ORDER BY id', (value,))

    def count_by_name(self):
        """Rows per name, the largest group first."""
        return database.query('SELECT name, COUNT(*) AS number FROM vessels '
                              'GROUP BY name ORDER BY number DESC, name')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM vessels WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM vessels WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = VesselStore()
