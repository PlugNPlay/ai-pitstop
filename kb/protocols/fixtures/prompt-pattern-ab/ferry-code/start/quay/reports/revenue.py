"""Income per day."""
from quay.core import database, flags
from quay.core.scheduler import job
from quay.reports.table import as_csv, as_text


@job('reports.revenue', days='weekdays', at='22:30')
def revenue():
    rows = database.query("SELECT created, SUM(price) AS total FROM bookings WHERE status != 'cancelled' GROUP BY created")
    return as_csv(rows) if flags.enabled('reports.csv') else as_text(rows)
