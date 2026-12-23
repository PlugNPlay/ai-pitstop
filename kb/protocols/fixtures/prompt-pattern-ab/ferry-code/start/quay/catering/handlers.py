"""Meals ordered per sailing: what the API calls."""
from quay.catering import service
from quay.catering.store import store
from quay.core.permissions import require


def show(request):
    require(request.user, 'catering.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'catering.view')
    return store.by_sailing_id(request.text('sailing_id'))


def order(request):
    require(request.user, 'catering.order')
    return service.order(request.number('id'))


def deliver(request):
    require(request.user, 'catering.deliver')
    return service.deliver(request.number('id'))
