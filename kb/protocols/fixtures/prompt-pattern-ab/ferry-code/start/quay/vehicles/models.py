"""Vehicles on the car deck: data class and status names."""
from dataclasses import dataclass

STATUSES = ('announced', 'loaded', 'unloaded')


@dataclass
class Vehicle:
    id: int = 0
    plate: str = ''
    kind: str = 'car'
    length_m: float = 4.5
    height_m: float = 1.6
    booking_id: int = 0
    status: str = 'announced'
    created: str = ''

    def is_final(self):
        return self.status == 'unloaded'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.plate, str) or len(self.plate) > 12:
            found.append('plate: text of at most 12 characters')
        if not isinstance(self.kind, str) or len(self.kind) > 80:
            found.append('kind: text of at most 80 characters')
        if not isinstance(self.length_m, (int, float)) or self.length_m < 0:
            found.append('length m: a number, not below 0')
        if not isinstance(self.height_m, (int, float)) or self.height_m < 0:
            found.append('height m: a number, not below 0')
        if not isinstance(self.booking_id, (int, float)) or self.booking_id < 0:
            found.append('booking id: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'plate': {'screen': 'Plate', 'paper': 'PLATE', 'width': 8},
    'kind': {'screen': 'Kind', 'paper': 'KIND', 'width': 8},
    'length_m': {'screen': 'Length m', 'paper': 'LENGTH M', 'width': 10},
    'height_m': {'screen': 'Height m', 'paper': 'HEIGHT M', 'width': 10},
    'booking_id': {'screen': 'Booking id', 'paper': 'BOOKING ID', 'width': 12},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One vehicle as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())


# lane class of each kind of vehicle, used for prices and fees
LANE_CLASS = {
    'none': 'foot',
    'bicycle': 'foot',
    'motorcycle': 'small',
    'car': 'small',
    'van': 'medium',
    'trailer': 'medium',
    'campervan': 'large',
    'coach': 'coach',
}
