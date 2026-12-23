"""Jobs of one day in the week."""
from quay.core import settings
from quay.core.scheduler import job
from quay.crews.store import store as crews
from quay.vessels.store import store as vessels


@job('crews.rota', days='sun', at='18:00')
def rota():
    free = [member for rank in ('master', 'mate', 'engineer') for member in crews.by_rank(rank) if member.status == 'available']
    return {week: free[week::3] for week in range(settings.number('crews.rota_weeks'))}


@job('vessels.inspection_list', days='mon', at='05:00')
def inspection_list():
    return [vessel.name for vessel in vessels.recent(3650) if vessel.status == 'in_service']
