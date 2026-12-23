"""Signals of the old back office, not connected with quay.core.events."""
_receivers = {}


def receiver(name):
    def add(function):
        _receivers.setdefault(name, []).append(function)
        return function
    return add


def fire(name, *values):
    for function in _receivers.get(name, []):
        function(*values)
