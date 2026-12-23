"""Switches that operations can set without a release."""
import os

PREFIX = 'QUAY_FLAG_'
DEFAULT = {
    'outbound.mail': True,
    'outbound.sms': True,
    'outbound.push': False,
    'reports.csv': True,
}


def enabled(name):
    value = os.environ.get(PREFIX + name.replace('.', '_').upper())
    return DEFAULT[name] if value is None else value.lower() not in ('0', 'no', 'off')
