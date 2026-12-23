"""Points accounts of regular customers: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.loyalty.models import Account


class AccountStore(Store):
    table = 'loyalty'
    record = Account
    columns = ('passenger_id', 'points', 'tier', 'last_activity', 'status', 'created')

    def by_passenger_id(self, value):
        return self.rows('SELECT * FROM loyalty WHERE passenger_id = ? ORDER BY id', (value,))

    def count_by_passenger_id(self):
        """Rows per passenger id, the largest group first."""
        return database.query('SELECT passenger_id, COUNT(*) AS number FROM loyalty '
                              'GROUP BY passenger_id ORDER BY number DESC, passenger_id')

    def by_tier(self, value):
        return self.rows('SELECT * FROM loyalty WHERE tier = ? ORDER BY id', (value,))

    def count_by_tier(self):
        """Rows per tier, the largest group first."""
        return database.query('SELECT tier, COUNT(*) AS number FROM loyalty '
                              'GROUP BY tier ORDER BY number DESC, tier')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM loyalty WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM loyalty WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))

    def idle_since(self, days):
        return self.rows("SELECT * FROM loyalty WHERE status = 'active' AND last_activity < date('now', ?)", (f'-{days} days',))


store = AccountStore()
