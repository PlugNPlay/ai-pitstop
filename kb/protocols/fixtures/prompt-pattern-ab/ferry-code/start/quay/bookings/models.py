"""Bookings of passengers and their vehicles: data class and status names."""
from dataclasses import dataclass

STATUSES = ('draft', 'confirmed', 'changed', 'cancelled')


@dataclass
class Booking:
    id: int = 0
    reference: str = ''
    sailing_id: int = 0
    passenger_count: int = 1
    vehicle_kind: str = 'none'
    price: float = 0.0
    channel: str = 'web'
    status: str = 'draft'
    created: str = ''

    def is_final(self):
        return self.status == 'cancelled'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.reference, str) or len(self.reference) > 10:
            found.append('reference: text of at most 10 characters')
        if not isinstance(self.sailing_id, (int, float)) or self.sailing_id < 0:
            found.append('sailing id: a number, not below 0')
        if not isinstance(self.passenger_count, (int, float)) or self.passenger_count < 0:
            found.append('passenger count: a number, not below 0')
        if not isinstance(self.vehicle_kind, str) or len(self.vehicle_kind) > 80:
            found.append('vehicle kind: text of at most 80 characters')
        if not isinstance(self.price, (int, float)) or self.price < 0:
            found.append('price: a number, not below 0')
        if not isinstance(self.channel, str) or len(self.channel) > 80:
            found.append('channel: text of at most 80 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'reference': {'screen': 'Reference', 'paper': 'REFERENCE', 'width': 11},
    'sailing_id': {'screen': 'Sailing id', 'paper': 'SAILING ID', 'width': 12},
    'passenger_count': {'screen': 'Passenger count', 'paper': 'PASSENGER COUNT', 'width': 17},
    'vehicle_kind': {'screen': 'Vehicle kind', 'paper': 'VEHICLE KIND', 'width': 14},
    'price': {'screen': 'Price', 'paper': 'PRICE', 'width': 8},
    'channel': {'screen': 'Channel', 'paper': 'CHANNEL', 'width': 9},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One booking as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
