"""Messages to the phone app."""
from quay.notify.base import Sender


class PushSender(Sender):
    channel = 'push'
    flag = 'outbound.push'
    url = 'https://push.gateway.example/notify'


def ask_for_review(passenger, **_):
    return PushSender().send(passenger.id, 'How was your crossing?')
