"""Bookings of passengers and their vehicles: what the API calls."""
from quay.bookings import service
from quay.bookings.models import Booking
from quay.bookings.store import store
from quay.core.errors import SailingFull
from quay.core.permissions import require


def create(request):
    require(request.user, 'bookings.create')
    booking = Booking(sailing_id=request.number('sailing_id'), passenger_count=request.number('passengers'))
    try:
        return service.place(booking, request.number('lane_metres'))
    except SailingFull as full:
        return {'waiting_list': True, 'reason': str(full)}


def show(request):
    require(request.user, 'bookings.view')
    return store.get(request.number('id'))


def search(request):
    require(request.user, 'bookings.view')
    return store.by_reference(request.text('reference'))


def confirm(request):
    require(request.user, 'bookings.confirm')
    return service.confirm(request.number('id'))


def change(request):
    require(request.user, 'bookings.change')
    return service.change(request.number('id'))


def cancel(request):
    require(request.user, 'bookings.cancel')
    return service.cancel(request.number('id'), request.number('hours_left'), request.text('departure'))
