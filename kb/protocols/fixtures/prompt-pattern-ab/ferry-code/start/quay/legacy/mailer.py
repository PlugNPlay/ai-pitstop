"""Mail of the old back office."""
import os
import smtplib

from quay.legacy.signals import receiver

TIMEOUT = 30


@receiver('booking.cancelled')
def mail_cancellation(reference, address):
    if os.environ.get('QUAY_MAIL_OFF'):
        return
    with smtplib.SMTP('localhost', timeout=TIMEOUT) as server:
        server.sendmail('desk@quay.example', [address], f'Subject: {reference}\n\nCancelled.')
