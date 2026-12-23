"""Unaccompanied freight: what the API calls."""
from quay.cargo import service
from quay.cargo.store import store
from quay.core.permissions import require


def show(request):
    require(request.user, 'cargo.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'cargo.view')
    return store.by_shipper(request.text('shipper'))


def accept(request):
    require(request.user, 'cargo.accept')
    return service.accept(request.number('id'))


def stow(request):
    require(request.user, 'cargo.stow')
    return service.stow(request.number('id'))


def refuse(request):
    require(request.user, 'cargo.refuse')
    return service.refuse(request.number('id'))
