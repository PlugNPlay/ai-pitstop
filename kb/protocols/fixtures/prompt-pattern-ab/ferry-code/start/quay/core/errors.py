"""Errors the back office raises on purpose. `code` goes to the client, `status` is the usual HTTP status."""


class QuayError(Exception):
    code = 'error'
    status = 400


class NotFound(QuayError):
    code = 'not_found'
    status = 404


class Forbidden(QuayError):
    code = 'forbidden'
    status = 403


class Conflict(QuayError):
    code = 'conflict'
    status = 409


class WrongStatus(Conflict):
    code = 'wrong_status'


class RefundClosed(Conflict):
    code = 'refund_closed'


class SailingFull(Conflict):
    code = 'sailing_full'


class ServiceDue(Conflict):
    code = 'service_due'


class LimitExceeded(QuayError):
    code = 'limit'
    status = 422


class TooMany(LimitExceeded):
    code = 'too_many'


class TooLarge(LimitExceeded):
    code = 'too_large'


class TooLate(LimitExceeded):
    code = 'too_late'


class TooManyHours(LimitExceeded):
    code = 'too_many_hours'


class NeedsInsurance(LimitExceeded):
    code = 'needs_insurance'


class NeedsAuthority(LimitExceeded):
    code = 'needs_authority'
