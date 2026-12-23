"""Seasons of the timetable."""
from quay.core import settings

MONTHS = {
    'summer': (6, 7, 8),
    'winter': (11, 12, 1, 2),
}


def season(day):
    return next((name for name, months in MONTHS.items() if day.month in months), 'shoulder')


def season_factor(day):
    return settings.number(f'fares.season.{season(day)}')
