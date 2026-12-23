"""Meals ordered per sailing: the rules."""
from quay.catering.store import store
from quay.core import errors, events, settings, topics
from quay.fares.rounding import round_up


def order(meal_order_id):
    """planned -> ordered. Raises WrongStatus for catering in any other status."""
    meal_order = store.get(meal_order_id)
    if meal_order.status not in ('planned',):
        raise errors.WrongStatus(f'meal_order {meal_order_id} is {meal_order.status}')
    meal_order.status = 'ordered'
    store.save(meal_order)
    events.publish(topics.MEAL_ORDER_ORDERED, meal_order=meal_order)
    return meal_order


def order_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(order(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def deliver(meal_order_id):
    """ordered -> delivered. Raises WrongStatus for catering in any other status."""
    meal_order = store.get(meal_order_id)
    if meal_order.status not in ('ordered',):
        raise errors.WrongStatus(f'meal_order {meal_order_id} is {meal_order.status}')
    meal_order.status = 'delivered'
    store.save(meal_order)
    events.publish(topics.MEAL_ORDER_DELIVERED, meal_order=meal_order)
    return meal_order


def deliver_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(deliver(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def bill(meal_order):
    """Amount the caterer may charge for an order."""
    rules = settings.section('catering')
    count = max(meal_order.meals, rules['minimum_meals'])
    return round_up(count * meal_order.unit_price * (1 + rules['service_share']))


def recount_meals(booking, **_):
    for meal_order in store.by_sailing_id(booking.sailing_id):
        meal_order.meals = max(0, meal_order.meals - booking.passenger_count)
        store.save(meal_order)


for _topic in (topics.BOOKING_CHANGED, topics.BOOKING_CANCELLED):
    events.on(_topic)(recount_meals)
