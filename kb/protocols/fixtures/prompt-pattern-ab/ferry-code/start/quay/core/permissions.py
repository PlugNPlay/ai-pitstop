"""Who may do what. A deny counts more than an allow, also when it is inherited."""
from fnmatch import fnmatch

from quay.core.errors import Forbidden

ROLES = {
    'clerk': {'allow': ['bookings.*', 'passengers.*', 'vehicles.*', 'refunds.view']},
    'purser': {'inherits': ['clerk'], 'allow': ['catering.*', 'loyalty.view']},
    'finance_clerk': {'inherits': ['clerk'], 'allow': ['refunds.approve', 'refunds.reject', 'loyalty.*']},
    'finance_lead': {'inherits': ['finance_clerk'], 'allow': ['refunds.approve_large', 'refunds.pay']},
    'controller': {'inherits': ['finance_lead'], 'deny': ['refunds.approve*', 'refunds.pay']},
    'harbour_master': {'allow': ['berths.*', 'vessels.view', 'sailings.view']},
    'duty_manager': {'inherits': ['clerk'], 'allow': ['sailings.*', 'crews.*', 'refunds.*', 'incidents.*']},
    'regional_manager': {'inherits': ['duty_manager', 'harbour_master'], 'allow': ['vessels.*', 'cargo.*']},
    'trainee_manager': {'inherits': ['duty_manager'], 'deny': ['refunds.approve_large', 'crews.release']},
    'auditor': {'allow': ['*.view']},
    'admin': {'allow': ['*']},
}


def _rules(role, kind):
    entry = ROLES[role]
    found = list(entry.get(kind, []))
    for parent in entry.get('inherits', []):
        found += _rules(parent, kind)
    return found


def allowed(role, action):
    if any(fnmatch(action, rule) for rule in _rules(role, 'deny')):
        return False
    return any(fnmatch(action, rule) for rule in _rules(role, 'allow'))


def require(user, action):
    if not allowed(user.role, action):
        raise Forbidden(f'{user.role} may not do {action}')
