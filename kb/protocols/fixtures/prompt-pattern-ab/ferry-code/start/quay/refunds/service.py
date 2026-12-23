"""Money that goes back to customers: the rules."""
from quay.core import errors, events, settings, topics
from quay.core.permissions import require
from quay.fares.rounding import round_fare
from quay.refunds.models import Refund
from quay.refunds.store import store


def _require_open(refund):
    if refund.status in ('paid', 'rejected'):
        raise errors.RefundClosed(f'refund {refund.id} is {refund.status}')


@events.on(topics.BOOKING_CANCELLED)
def open_for_booking(booking, kept_percent=0, **_):
    amount = round_fare(booking.price * (100 - kept_percent) / 100, mode='down')
    return store.save(Refund(booking_id=booking.id, amount=amount, reason='cancelled'))


def approve(user, refund_id):
    refund = store.get(refund_id)
    _require_open(refund)
    if refund.amount > settings.number('refunds.large_amount'):
        require(user, 'refunds.approve_large')
    refund.status = 'approved'
    return store.save(refund)


def reject(refund_id, reason):
    refund = store.get(refund_id)
    _require_open(refund)
    refund.status, refund.reason = 'rejected', reason
    events.publish(topics.REFUND_REJECTED, refund=refund)
    return store.save(refund)


def pay(refund_id):
    refund = store.get(refund_id)
    if refund.status != 'approved':
        raise errors.WrongStatus(f'refund {refund_id} is {refund.status}')
    refund.status = 'paid'
    events.publish(topics.REFUND_PAID, refund=refund)
    return store.save(refund)
