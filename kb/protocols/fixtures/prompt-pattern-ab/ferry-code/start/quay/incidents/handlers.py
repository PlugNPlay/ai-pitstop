"""Reports about accidents and damage: what the API calls."""
from quay.core.permissions import require
from quay.incidents import service
from quay.incidents.store import store


def show(request):
    require(request.user, 'incidents.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'incidents.view')
    return store.by_sailing_id(request.text('sailing_id'))


def review(request):
    require(request.user, 'incidents.review')
    return service.review(request.number('id'))


def close(request):
    require(request.user, 'incidents.close')
    return service.close(request.number('id'))
