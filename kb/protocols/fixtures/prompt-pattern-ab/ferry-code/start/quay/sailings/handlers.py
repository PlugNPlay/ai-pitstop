"""Departures of the timetable: what the API calls."""
from quay.core.permissions import require
from quay.sailings import service
from quay.sailings.store import store


def show(request):
    require(request.user, 'sailings.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'sailings.view')
    return store.by_route(request.text('route'))


def open_sales(request):
    require(request.user, 'sailings.open_sales')
    return service.open_sales(request.number('id'))


def depart(request):
    require(request.user, 'sailings.depart')
    return service.depart(request.number('id'))


def cancel(request):
    require(request.user, 'sailings.cancel')
    return service.cancel(request.number('id'))
