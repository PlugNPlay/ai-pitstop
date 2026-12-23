"""Meals ordered per sailing: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.catering.models import MealOrder


class MealOrderStore(Store):
    table = 'catering'
    record = MealOrder
    columns = ('sailing_id', 'meals', 'vegetarian', 'unit_price', 'status', 'created')

    def by_sailing_id(self, value):
        return self.rows('SELECT * FROM catering WHERE sailing_id = ? ORDER BY id', (value,))

    def count_by_sailing_id(self):
        """Rows per sailing id, the largest group first."""
        return database.query('SELECT sailing_id, COUNT(*) AS number FROM catering '
                              'GROUP BY sailing_id ORDER BY number DESC, sailing_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM catering WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM catering WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = MealOrderStore()
