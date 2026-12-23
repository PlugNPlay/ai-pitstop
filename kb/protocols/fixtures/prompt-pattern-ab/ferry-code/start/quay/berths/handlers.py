"""Berths in the ports: what the API calls."""
from quay.berths import service
from quay.berths.store import store
from quay.core.permissions import require


def show(request):
    require(request.user, 'berths.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'berths.view')
    return store.by_port(request.text('port'))


def reserve(request):
    require(request.user, 'berths.reserve')
    return service.reserve(request.number('id'))


def occupy(request):
    require(request.user, 'berths.occupy')
    return service.occupy(request.number('id'))


def leave(request):
    require(request.user, 'berths.leave')
    return service.leave(request.number('id'))


def close(request):
    require(request.user, 'berths.close')
    return service.close(request.number('id'))
