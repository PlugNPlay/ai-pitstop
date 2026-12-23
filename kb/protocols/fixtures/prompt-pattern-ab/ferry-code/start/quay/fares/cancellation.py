"""What the line keeps of the price when a booking is cancelled."""
from quay.core import settings
from quay.fares.seasons import season
from quay.vehicles.models import LANE_CLASS

# lane class -> (at least so many hours before departure, percent of the price the line keeps)
KEPT = {
    'foot': ((24, 0), (6, 25), (0, 70)),
    'small': ((72, 0), (24, 30), (0, 80)),
    'medium': ((72, 10), (24, 45), (0, 85)),
    'large': ((96, 10), (48, 40), (24, 60), (0, 90)),
    'coach': ((168, 20), (48, 50), (0, 100)),
}


def kept_percent(vehicle_kind, hours_left, departure):
    percent = next(share for hours, share in KEPT[LANE_CLASS[vehicle_kind]] if hours_left >= hours)
    if season(departure) == 'winter':
        percent = max(0, percent - settings.number('fares.winter_relief'))
    return percent
