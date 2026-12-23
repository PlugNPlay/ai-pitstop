"""Reports about accidents and damage: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.incidents.models import Incident


class IncidentStore(Store):
    table = 'incidents'
    record = Incident
    columns = ('sailing_id', 'severity', 'summary', 'reported_by', 'status', 'created')

    def by_sailing_id(self, value):
        return self.rows('SELECT * FROM incidents WHERE sailing_id = ? ORDER BY id', (value,))

    def count_by_sailing_id(self):
        """Rows per sailing id, the largest group first."""
        return database.query('SELECT sailing_id, COUNT(*) AS number FROM incidents '
                              'GROUP BY sailing_id ORDER BY number DESC, sailing_id')

    def by_severity(self, value):
        return self.rows('SELECT * FROM incidents WHERE severity = ? ORDER BY id', (value,))

    def count_by_severity(self):
        """Rows per severity, the largest group first."""
        return database.query('SELECT severity, COUNT(*) AS number FROM incidents '
                              'GROUP BY severity ORDER BY number DESC, severity')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM incidents WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM incidents WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = IncidentStore()
