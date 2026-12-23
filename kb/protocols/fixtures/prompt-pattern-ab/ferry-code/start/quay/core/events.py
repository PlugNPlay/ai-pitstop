"""Events inside the process. A subscriber gets the payload as keyword arguments."""
from collections import defaultdict

_subscribers = defaultdict(list)


def on(topic):
    """Decorator: call the function whenever `topic` is published."""
    def add(function):
        _subscribers[topic].append(function)
        return function
    return add


def connect(table):
    """The same for many at once: topic -> functions."""
    for topic, functions in table.items():
        _subscribers[topic].extend(functions)


def publish(topic, **payload):
    return [function(**payload) for function in _subscribers[topic]]
