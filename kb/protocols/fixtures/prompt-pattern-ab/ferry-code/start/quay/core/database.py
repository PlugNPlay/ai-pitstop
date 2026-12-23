"""One SQLite connection per process."""
import os
import sqlite3
from functools import lru_cache


@lru_cache(maxsize=1)
def connection():
    link = sqlite3.connect(os.environ.get('QUAY_DATABASE', 'quay.db'))
    link.row_factory = sqlite3.Row
    return link


def query(sql, values=()):
    return [dict(row) for row in connection().execute(sql, values)]


def execute(sql, values=()):
    with connection() as link:
        return link.execute(sql, values).lastrowid
