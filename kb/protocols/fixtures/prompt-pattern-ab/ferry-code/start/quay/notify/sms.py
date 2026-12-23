"""Text messages for news that cannot wait."""
from quay.notify.base import Sender


class SmsSender(Sender):
    channel = 'sms'
    flag = 'outbound.sms'
    url = 'https://sms.gateway.example/send'


def warn_sailing_cancelled(sailing, **_):
    return SmsSender().send(sailing.id, f'The sailing {sailing.route} at {sailing.departure} is cancelled.')


def tell_departure(sailing, **_):
    return SmsSender().send(sailing.id, f'{sailing.route} has left the port.')
