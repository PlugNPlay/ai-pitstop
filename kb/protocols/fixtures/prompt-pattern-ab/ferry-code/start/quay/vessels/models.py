"""The ships of the fleet: data class and status names."""
from dataclasses import dataclass

STATUSES = ('in_service', 'docked', 'retired')


@dataclass
class Vessel:
    id: int = 0
    name: str = ''
    lane_metres: float = 0.0
    seats: int = 0
    built: int = 2000
    engine_hours: int = 0
    status: str = 'in_service'
    created: str = ''

    def is_final(self):
        return self.status == 'retired'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.name, str) or len(self.name) > 80:
            found.append('name: text of at most 80 characters')
        if not isinstance(self.lane_metres, (int, float)) or self.lane_metres < 0:
            found.append('lane metres: a number, not below 0')
        if not isinstance(self.seats, (int, float)) or self.seats < 0:
            found.append('seats: a number, not below 0')
        if not isinstance(self.built, (int, float)) or self.built < 0:
            found.append('built: a number, not below 0')
        if not isinstance(self.engine_hours, (int, float)) or self.engine_hours < 0:
            found.append('engine hours: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'name': {'screen': 'Name', 'paper': 'NAME', 'width': 8},
    'lane_metres': {'screen': 'Lane metres', 'paper': 'LANE METRES', 'width': 13},
    'seats': {'screen': 'Seats', 'paper': 'SEATS', 'width': 8},
    'built': {'screen': 'Built', 'paper': 'BUILT', 'width': 8},
    'engine_hours': {'screen': 'Engine hours', 'paper': 'ENGINE HOURS', 'width': 14},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One vessel as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
