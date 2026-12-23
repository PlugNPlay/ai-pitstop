"""Jobs that run by the clock."""
from quay.core import settings

ALL_DAYS = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')
GROUPS = {
    'daily': ALL_DAYS,
    'weekdays': ALL_DAYS[:5],
    'weekend': ALL_DAYS[5:],
    'quiet': ('tue', 'sun'),
}
JOBS = {}


def job(name, days='daily', at='02:00'):
    """Decorator. `days` is a group, one day, or a tuple of days."""
    def add(function):
        JOBS[name] = (GROUPS.get(days, (days,)) if isinstance(days, str) else days, at, function)
        return function
    return add


def due(day):
    """Names of the jobs that run on a day, in the order of their time."""
    off = settings.get('jobs.disabled')
    return [name for name, (days, at, _) in sorted(JOBS.items(), key=lambda item: item[1][1]) if day in days and name not in off]


def run(name):
    return JOBS[name][2]()
