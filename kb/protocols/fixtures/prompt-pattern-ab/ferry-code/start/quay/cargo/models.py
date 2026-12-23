"""Unaccompanied freight: data class and status names."""
from dataclasses import dataclass

STATUSES = ('offered', 'accepted', 'stowed', 'refused')


@dataclass
class Consignment:
    id: int = 0
    shipper: str = ''
    weight_kg: float = 0.0
    hazard_class: str = ''
    sailing_id: int = 0
    declared_value: float = 0.0
    status: str = 'offered'
    created: str = ''

    def is_final(self):
        return self.status == 'refused'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.shipper, str) or len(self.shipper) > 80:
            found.append('shipper: text of at most 80 characters')
        if not isinstance(self.weight_kg, (int, float)) or self.weight_kg < 0:
            found.append('weight kg: a number, not below 0')
        if not isinstance(self.hazard_class, str) or len(self.hazard_class) > 80:
            found.append('hazard class: text of at most 80 characters')
        if not isinstance(self.sailing_id, (int, float)) or self.sailing_id < 0:
            found.append('sailing id: a number, not below 0')
        if not isinstance(self.declared_value, (int, float)) or self.declared_value < 0:
            found.append('declared value: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'shipper': {'screen': 'Shipper', 'paper': 'SHIPPER', 'width': 9},
    'weight_kg': {'screen': 'Weight kg', 'paper': 'WEIGHT KG', 'width': 11},
    'hazard_class': {'screen': 'Hazard class', 'paper': 'HAZARD CLASS', 'width': 14},
    'sailing_id': {'screen': 'Sailing id', 'paper': 'SAILING ID', 'width': 12},
    'declared_value': {'screen': 'Declared value', 'paper': 'DECLARED VALUE', 'width': 16},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One consignment as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())


HAZARD_CLASSES = {'1': 'explosives', '2': 'gases', '3': 'flammable liquids', '8': 'corrosives'}
