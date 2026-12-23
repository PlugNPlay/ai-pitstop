"""What all channels share."""
import json
from urllib.request import Request, urlopen

from quay.core import flags, settings


class Sender:
    channel = ''
    flag = ''
    url = ''

    def __init__(self):
        self.timeout = settings.number(f'notify.{self.channel}.timeout')
        self.sender = settings.get(f'notify.{self.channel}.sender')

    def send(self, to, text):
        if not flags.enabled(self.flag):
            return False
        body = json.dumps({'from': self.sender, 'to': to, 'text': text}).encode()
        with urlopen(Request(self.url, body, {'Content-Type': 'application/json'}), timeout=self.timeout) as answer:
            return answer.status == 202
