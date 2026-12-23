"""List of the people on board, for the coast guard."""
from quay.core import database, events, topics
from quay.reports.table import as_text


@events.on(topics.SAILING_DEPARTED)
def manifest(sailing, **_):
    return as_text(database.query("SELECT p.full_name, p.nationality FROM passengers p JOIN bookings b ON b.id = p.booking_id "
                                  "WHERE b.sailing_id = ? AND p.status = 'boarded'", (sailing.id,)))
