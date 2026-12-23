"""Money that goes back to customers: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.refunds.models import Refund


class RefundStore(Store):
    table = 'refunds'
    record = Refund
    columns = ('booking_id', 'amount', 'reason', 'iban', 'status', 'created')

    def by_booking_id(self, value):
        return self.rows('SELECT * FROM refunds WHERE booking_id = ? ORDER BY id', (value,))

    def count_by_booking_id(self):
        """Rows per booking id, the largest group first."""
        return database.query('SELECT booking_id, COUNT(*) AS number FROM refunds '
                              'GROUP BY booking_id ORDER BY number DESC, booking_id')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM refunds WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM refunds WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))


store = RefundStore()
