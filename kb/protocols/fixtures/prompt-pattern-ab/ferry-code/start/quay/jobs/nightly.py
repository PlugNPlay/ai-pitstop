"""Jobs of every night."""
import shutil

from quay.bookings.store import store as bookings
from quay.core.scheduler import job


@job('ledger.close', at='00:10')
def close_ledger():
    return sum(booking.price for booking in bookings.recent(1) if booking.status != 'cancelled')


@job('backups.run', days='daily', at='01:00')
def back_up():
    return shutil.copy('quay.db', 'quay.db.bak')
