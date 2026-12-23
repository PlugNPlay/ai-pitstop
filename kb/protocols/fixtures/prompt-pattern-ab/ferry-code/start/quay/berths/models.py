"""Berths in the ports: data class and status names."""
from dataclasses import dataclass

STATUSES = ('free', 'reserved', 'occupied', 'closed')


@dataclass
class Berth:
    id: int = 0
    code: str = ''
    port: str = ''
    length_m: float = 0.0
    turnaround_minutes: int = 45
    vessel_id: int = 0
    status: str = 'free'
    created: str = ''

    def is_final(self):
        return self.status == 'closed'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.code, str) or len(self.code) > 6:
            found.append('code: text of at most 6 characters')
        if not isinstance(self.port, str) or len(self.port) > 80:
            found.append('port: text of at most 80 characters')
        if not isinstance(self.length_m, (int, float)) or self.length_m < 0:
            found.append('length m: a number, not below 0')
        if not isinstance(self.turnaround_minutes, (int, float)) or self.turnaround_minutes < 0:
            found.append('turnaround minutes: a number, not below 0')
        if not isinstance(self.vessel_id, (int, float)) or self.vessel_id < 0:
            found.append('vessel id: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'code': {'screen': 'Code', 'paper': 'CODE', 'width': 8},
    'port': {'screen': 'Port', 'paper': 'PORT', 'width': 8},
    'length_m': {'screen': 'Length m', 'paper': 'LENGTH M', 'width': 10},
    'turnaround_minutes': {'screen': 'Turnaround minutes', 'paper': 'TURNAROUND MINUTES', 'width': 20},
    'vessel_id': {'screen': 'Vessel id', 'paper': 'VESSEL ID', 'width': 11},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One berth as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
