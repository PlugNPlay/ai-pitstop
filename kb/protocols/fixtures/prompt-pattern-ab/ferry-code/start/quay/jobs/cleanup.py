"""Old data."""
from quay.core import settings
from quay.core.scheduler import job
from quay.incidents.store import store as incidents
from quay.passengers import service
from quay.passengers.store import store as passengers

QUIET_NIGHTS = ('wed', 'sun')


@job('passengers.forget', days=QUIET_NIGHTS, at='02:30')
def forget_old():
    return [service.forget(passenger) for passenger in passengers.older_than(settings.number('passengers.keep_years'))]


@job('incidents.archive', days='quiet', at='02:45')
def archive_incidents():
    kept = {incident.id for incident in incidents.recent(settings.number('incidents.archive_after_days'))}
    return [incident for incident in incidents.page(0) if incident.id not in kept]
