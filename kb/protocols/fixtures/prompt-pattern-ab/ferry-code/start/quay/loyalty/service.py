"""Points accounts of regular customers: the rules."""
from quay.core import errors, events, settings, topics
from quay.core.scheduler import job
from quay.fares.rounding import round_fare as whole
from quay.loyalty.models import tier_for
from quay.loyalty.store import store

ROUNDING = 'up'


def freeze(account_id):
    """active -> frozen. Raises WrongStatus for loyalty in any other status."""
    account = store.get(account_id)
    if account.status not in ('active',):
        raise errors.WrongStatus(f'account {account_id} is {account.status}')
    account.status = 'frozen'
    store.save(account)
    events.publish(topics.ACCOUNT_FROZEN, account=account)
    return account


def freeze_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(freeze(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def unfreeze(account_id):
    """frozen -> active. Raises WrongStatus for loyalty in any other status."""
    account = store.get(account_id)
    if account.status not in ('frozen',):
        raise errors.WrongStatus(f'account {account_id} is {account.status}')
    account.status = 'active'
    store.save(account)
    events.publish(topics.ACCOUNT_UNFROZEN, account=account)
    return account


def unfreeze_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(unfreeze(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def close(account_id):
    """active or frozen -> closed. Raises WrongStatus for loyalty in any other status."""
    account = store.get(account_id)
    if account.status not in ('active', 'frozen'):
        raise errors.WrongStatus(f'account {account_id} is {account.status}')
    account.status = 'closed'
    store.save(account)
    events.publish(topics.ACCOUNT_CLOSED, account=account)
    return account


def close_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(close(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def credit(account, price):
    """Points for a paid booking."""
    account.points += int(whole(price * settings.number('loyalty.points_per_euro'), mode=ROUNDING))
    account.tier = tier_for(account.points)
    return store.save(account)


@events.on('booking.cancelled')
def take_back_points(booking, **_):
    for account in store.by_passenger_id(booking.id):
        account.points = max(0, account.points - int(booking.price * settings.number('loyalty.points_per_euro')))
        store.save(account)


@job('loyalty.expire', days='sun', at='03:30')
def expire():
    return [close(account.id) for account in store.idle_since(settings.number('loyalty.expiry_days'))]
