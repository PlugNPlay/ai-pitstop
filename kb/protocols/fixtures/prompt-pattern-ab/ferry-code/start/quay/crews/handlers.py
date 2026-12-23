"""Crew members and their duty: what the API calls."""
from quay.core.permissions import require
from quay.crews import service
from quay.crews.store import store


def show(request):
    require(request.user, 'crews.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'crews.view')
    return store.by_vessel_id(request.text('vessel_id'))


def sign_on(request):
    require(request.user, 'crews.sign_on')
    return service.sign_on(request.number('id'))


def sign_off(request):
    require(request.user, 'crews.sign_off')
    return service.sign_off(request.number('id'))


def release(request):
    require(request.user, 'crews.release')
    return service.release(request.number('id'))
