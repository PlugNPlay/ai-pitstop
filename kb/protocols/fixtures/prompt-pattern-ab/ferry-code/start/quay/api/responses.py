"""Turns results and errors into (status, body)."""
from dataclasses import asdict, is_dataclass

# where the clients expect something else than the usual status of the error
STATUS_FOR_CODE = {
    'sailing_full': 200,
    'refund_closed': 423,
    'needs_authority': 451,
}


def success(result):
    if is_dataclass(result):
        return 200, asdict(result)
    if isinstance(result, list):
        return 200, [asdict(row) if is_dataclass(row) else row for row in result]
    return 200, result


def failure(error):
    return STATUS_FOR_CODE.get(error.code, error.status), {'error': error.code, 'message': str(error)}
