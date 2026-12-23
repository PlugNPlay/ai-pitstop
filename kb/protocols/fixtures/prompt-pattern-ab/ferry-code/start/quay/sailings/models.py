"""Departures of the timetable: data class and status names."""
from dataclasses import dataclass

STATUSES = ('planned', 'open', 'departed', 'cancelled')


@dataclass
class Sailing:
    id: int = 0
    route: str = ''
    vessel_id: int = 0
    departure: str = ''
    free_lane_metres: float = 0.0
    free_seats: int = 0
    delay_minutes: int = 0
    status: str = 'planned'
    created: str = ''

    def is_final(self):
        return self.status == 'cancelled'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.route, str) or len(self.route) > 40:
            found.append('route: text of at most 40 characters')
        if not isinstance(self.vessel_id, (int, float)) or self.vessel_id < 0:
            found.append('vessel id: a number, not below 0')
        if not isinstance(self.departure, str) or len(self.departure) > 80:
            found.append('departure: text of at most 80 characters')
        if not isinstance(self.free_lane_metres, (int, float)) or self.free_lane_metres < 0:
            found.append('free lane metres: a number, not below 0')
        if not isinstance(self.free_seats, (int, float)) or self.free_seats < 0:
            found.append('free seats: a number, not below 0')
        if not isinstance(self.delay_minutes, (int, float)) or self.delay_minutes < 0:
            found.append('delay minutes: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'route': {'screen': 'Route', 'paper': 'ROUTE', 'width': 8},
    'vessel_id': {'screen': 'Vessel id', 'paper': 'VESSEL ID', 'width': 11},
    'departure': {'screen': 'Departure', 'paper': 'DEPARTURE', 'width': 11},
    'free_lane_metres': {'screen': 'Free lane metres', 'paper': 'FREE LANE METRES', 'width': 18},
    'free_seats': {'screen': 'Free seats', 'paper': 'FREE SEATS', 'width': 12},
    'delay_minutes': {'screen': 'Delay minutes', 'paper': 'DELAY MINUTES', 'width': 15},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One sailing as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
