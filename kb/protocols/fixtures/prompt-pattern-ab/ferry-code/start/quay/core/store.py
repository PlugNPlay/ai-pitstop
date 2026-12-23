"""Base class of the stores: one table, one data class."""
from quay.core import database, settings
from quay.core.errors import NotFound


class Store:
    table = ''
    record = None
    columns = ()

    def rows(self, sql, values=()):
        return [self.record(**row) for row in database.query(sql, values)]

    def change(self, sql, values=()):
        return database.execute(sql, values)

    def get(self, number):
        found = self.rows(f'SELECT * FROM {self.table} WHERE id = ?', (number,))
        if not found:
            raise NotFound(f'{self.table}: no number {number}')
        return found[0]

    def recent(self, days):
        return self.rows(f"SELECT * FROM {self.table} WHERE created >= date('now', ?) ORDER BY id", (f'-{days} days',))

    def page(self, number):
        size = settings.number(f'{self.table}.page_size')
        return self.rows(f'SELECT * FROM {self.table} ORDER BY id LIMIT ? OFFSET ?', (size, size * number))

    def save(self, record):
        values = [getattr(record, column) for column in self.columns]
        if record.id:
            pairs = ', '.join(f'{column} = ?' for column in self.columns)
            self.change(f'UPDATE {self.table} SET {pairs} WHERE id = ?', (*values, record.id))
        else:
            marks = ', '.join('?' * len(values))
            record.id = self.change(f"INSERT INTO {self.table} ({', '.join(self.columns)}) VALUES ({marks})", values)
        return record
