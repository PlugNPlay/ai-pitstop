"""Loads every module that registers something (event subscribers, jobs)."""
from importlib import import_module

DOMAINS = ('bookings', 'passengers', 'vehicles', 'cargo', 'vessels', 'crews', 'berths', 'sailings', 'refunds', 'loyalty',
           'catering', 'incidents')
MODULES = [f'quay.{domain}.service' for domain in DOMAINS] + [
    'quay.notify.wiring', 'quay.notify.digest', 'quay.reports.occupancy', 'quay.reports.revenue', 'quay.reports.manifest',
    'quay.jobs.nightly', 'quay.jobs.weekly', 'quay.jobs.weekend', 'quay.jobs.cleanup']


def start():
    return [import_module(name) for name in MODULES]
