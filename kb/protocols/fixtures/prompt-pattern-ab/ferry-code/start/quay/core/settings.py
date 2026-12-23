"""Settings: the defaults below, then the file deploy/<QUAY_ENV>.toml."""
import os
import tomllib
from pathlib import Path

DEPLOY = Path(__file__).resolve().parents[2] / 'deploy'
DEFAULTS = {
    'berths.clearance_minutes': 15,
    'berths.turnaround_minutes': 45,
    'bookings.max_passengers': 9,
    'bookings.page_size': 50,
    'cargo.hazard_surcharge': 0.35,
    'cargo.max_declared_value': 80000,
    'cargo.max_weight_kg': 24000,
    'catering.minimum_meals': 12,
    'catering.service_share': 0.08,
    'crews.max_weekly_hours': 72,
    'crews.rota_weeks': 3,
    'fares.season.summer': 1.25,
    'fares.season.winter': 0.8,
    'fares.season.shoulder': 1.0,
    'fares.winter_relief': 15,
    'incidents.archive_after_days': 365,
    'incidents.max_local_severity': 2,
    'incidents.page_size': 20,
    'jobs.disabled': [],
    'loyalty.expiry_days': 730,
    'loyalty.points_per_euro': 2,
    'notify.email.sender': 'desk@quay.example',
    'notify.email.timeout': 15,
    'notify.push.sender': 'quay-app',
    'notify.push.timeout': 5,
    'notify.sms.sender': 'QUAY',
    'notify.sms.timeout': 12,
    'passengers.keep_years': 3,
    'passengers.page_size': 200,
    'refunds.large_amount': 500,
    'sailings.max_delay_minutes': 90,
    'sailings.timetable_weeks': 6,
    'vehicles.max_height_m': 4.2,
    'vehicles.wide_lane_factor': 1.4,
    'vessels.service_interval_hours': 1500,
}


def _flat(table, prefix=''):
    found = {}
    for key, value in table.items():
        if isinstance(value, dict):
            found.update(_flat(value, f'{prefix}{key}.'))
        else:
            found[prefix + key] = value
    return found


def _apply(values, path):
    table = tomllib.loads(path.read_text(encoding='utf-8'))
    more = table.pop('include', [])
    values.update(_flat(table))
    for name in more:
        _apply(values, path.parent / name)


def load():
    values = dict(DEFAULTS)
    _apply(values, DEPLOY / f"{os.environ.get('QUAY_ENV', 'development')}.toml")
    return values


def get(key):
    return load()[key]


def number(key):
    value = get(key)
    return value if isinstance(value, float) else int(value)


def section(name):
    """All settings of one area, without the name of the area."""
    return {key[len(name) + 1:]: value for key, value in load().items() if key.startswith(name + '.')}
