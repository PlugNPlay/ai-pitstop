"""Unaccompanied freight: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.cargo.models import Consignment


class ConsignmentStore(Store):
    table = 'cargo'
    record = Consignment
    columns = ('shipper', 'weight_kg', 'hazard_class', 'sailing_id', 'declared_value', 'status', 'created')

    def by_shipper(self, value):
        return self.rows('SELECT * FROM cargo WHERE shipper = ? ORDER BY id', (value,))

    def count_by_shipper(self):
        """Rows per shipper, the largest group first."""
        return database.query('SELECT shipper, COUNT(*) AS number FROM cargo '
                              'GROUP BY shipper ORDER BY number DESC, shipper')

    def by_sailing_id(self, value):
        return self.rows('SELECT * FROM cargo WHERE sailing_id = ? ORDER BY id', (value,))

    def count_by_sailing_id(self):
        """Rows per sailing id, the largest group first."""
        return database.query('SELECT sailing_id, COUNT(*) AS number FROM cargo '
                              'GROUP BY sailing_id ORDER BY number DESC, sailing_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM cargo WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM cargo WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = ConsignmentStore()
