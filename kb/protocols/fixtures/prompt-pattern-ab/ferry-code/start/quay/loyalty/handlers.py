"""Points accounts of regular customers: what the API calls."""
from quay.core.permissions import require
from quay.loyalty import service
from quay.loyalty.store import store


def show(request):
    require(request.user, 'loyalty.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'loyalty.view')
    return store.by_passenger_id(request.text('passenger_id'))


def freeze(request):
    require(request.user, 'loyalty.freeze')
    return service.freeze(request.number('id'))


def unfreeze(request):
    require(request.user, 'loyalty.unfreeze')
    return service.unfreeze(request.number('id'))


def close(request):
    require(request.user, 'loyalty.close')
    return service.close(request.number('id'))
