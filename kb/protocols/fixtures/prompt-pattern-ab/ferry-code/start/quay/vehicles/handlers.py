"""Vehicles on the car deck: what the API calls."""
from quay.core.permissions import require
from quay.vehicles import service
from quay.vehicles.store import store


def show(request):
    require(request.user, 'vehicles.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'vehicles.view')
    return store.by_plate(request.text('plate'))


def load(request):
    require(request.user, 'vehicles.load')
    return service.load(request.number('id'))


def unload(request):
    require(request.user, 'vehicles.unload')
    return service.unload(request.number('id'))
