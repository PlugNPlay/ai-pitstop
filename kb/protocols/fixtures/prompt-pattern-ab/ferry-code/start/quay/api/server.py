"""Finds the function for a request and calls it."""
import re
from importlib import import_module

from quay.api import responses
from quay.api.routes import ROUTES
from quay.core.errors import NotFound, QuayError


def _find(request):
    for method, path, target in ROUTES:
        match = re.fullmatch(path.replace('{id}', r'(?P<id>\d+)'), request.path)
        if match and method == request.method:
            request.values.update(match.groupdict())
            module, function = target.split(':')
            return getattr(import_module(module), function)
    raise NotFound(request.path)


def answer(request):
    try:
        return responses.success(_find(request)(request))
    except QuayError as error:
        return responses.failure(error)
