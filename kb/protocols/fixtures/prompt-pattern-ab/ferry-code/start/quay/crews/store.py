"""Crew members and their duty: access to the table."""
from quay.core import database
from quay.core.store import Store
from quay.crews.models import CrewMember


class CrewMemberStore(Store):
    table = 'crews'
    record = CrewMember
    columns = ('full_name', 'rank', 'vessel_id', 'hours_this_week', 'certificate_until', 'status', 'created')

    def by_vessel_id(self, value):
        return self.rows('SELECT * FROM crews WHERE vessel_id = ? ORDER BY id', (value,))

    def count_by_vessel_id(self):
        """Rows per vessel id, the largest group first."""
        return database.query('SELECT vessel_id, COUNT(*) AS number FROM crews '
                              'GROUP BY vessel_id ORDER BY number DESC, vessel_id')

    def by_rank(self, value):
        return self.rows('SELECT * FROM crews WHERE rank = ? ORDER BY id', (value,))

    def count_by_rank(self):
        """Rows per rank, the largest group first."""
        return database.query('SELECT rank, COUNT(*) AS number FROM crews '
                              'GROUP BY rank ORDER BY number DESC, rank')

    def with_status(self, *names):
        marks = ', '.join('?' * len(names))
        return self.rows(f'SELECT * FROM crews WHERE status IN ({marks}) ORDER BY id', names)

    def created_between(self, first, last):
        return self.rows('SELECT * FROM crews WHERE created BETWEEN ? AND ? ORDER BY created, id', (first, last))

    def certificates_ending(self, before):
        return self.rows('SELECT * FROM crews WHERE certificate_until < ? ORDER BY certificate_until', (before,))


store = CrewMemberStore()
