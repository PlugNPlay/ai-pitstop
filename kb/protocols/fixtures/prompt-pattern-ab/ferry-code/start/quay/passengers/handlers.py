"""People named on a booking: what the API calls."""
from quay.core.permissions import require
from quay.passengers import service
from quay.passengers.store import store


def show(request):
    require(request.user, 'passengers.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'passengers.view')
    return store.by_booking_id(request.text('booking_id'))


def board(request):
    require(request.user, 'passengers.board')
    return service.board(request.number('id'))


def mark_no_show(request):
    require(request.user, 'passengers.mark_no_show')
    return service.mark_no_show(request.number('id'))
