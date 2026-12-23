"""Jobs around the weekend traffic."""
from quay.berths.store import store as berths
from quay.catering.store import store as meals
from quay.core.scheduler import job


@job('berths.weekend_plan', days='fri', at='12:00')
def weekend_plan():
    return [berth.code for berth in berths.recent(3650) if berth.status == 'free']


@job('catering.restock', days='weekend', at='04:45')
def restock():
    return sum(order.meals for order in meals.recent(2))
