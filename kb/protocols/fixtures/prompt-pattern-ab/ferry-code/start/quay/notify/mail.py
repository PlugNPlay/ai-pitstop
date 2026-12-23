"""E-mail to customers."""
from quay.notify.base import Sender


class MailSender(Sender):
    channel = 'email'
    flag = 'outbound.mail'
    url = 'https://mail.gateway.example/v2/messages'


def send_confirmation(booking, **_):
    return MailSender().send(booking.reference, f'Your booking {booking.reference} is confirmed.')


def send_cancellation(booking, kept_percent=0, **_):
    return MailSender().send(booking.reference, f'Your booking {booking.reference} is cancelled, we keep {kept_percent} percent.')


def send_refund_note(refund, **_):
    return MailSender().send(refund.booking_id, f'We have sent {refund.amount:.2f} EUR back to you.')
