"""Money that goes back to customers: what the API calls."""
from quay.core.permissions import require
from quay.refunds import service
from quay.refunds.store import store


def show(request):
    require(request.user, 'refunds.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'refunds.view')
    return store.by_booking_id(request.text('booking_id'))


def approve(request):
    require(request.user, 'refunds.approve')
    return service.approve(request.user, request.number('id'))


def reject(request):
    require(request.user, 'refunds.reject')
    return service.reject(request.number('id'), request.text('reason'))


def pay(request):
    require(request.user, 'refunds.pay')
    return service.pay(request.number('id'))
