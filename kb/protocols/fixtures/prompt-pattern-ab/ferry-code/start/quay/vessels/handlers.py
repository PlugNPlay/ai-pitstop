"""The ships of the fleet: what the API calls."""
from quay.core.permissions import require
from quay.vessels import service
from quay.vessels.store import store


def show(request):
    require(request.user, 'vessels.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'vessels.view')
    return store.by_name(request.text('name'))


def dock(request):
    require(request.user, 'vessels.dock')
    return service.dock(request.number('id'))


def return_to_service(request):
    require(request.user, 'vessels.return_to_service')
    return service.return_to_service(request.number('id'))


def retire(request):
    require(request.user, 'vessels.retire')
    return service.retire(request.number('id'))
