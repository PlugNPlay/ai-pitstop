"""Points accounts of regular customers: data class and status names."""
from dataclasses import dataclass

STATUSES = ('active', 'frozen', 'closed')


@dataclass
class Account:
    id: int = 0
    passenger_id: int = 0
    points: int = 0
    tier: str = 'blue'
    last_activity: str = ''
    status: str = 'active'
    created: str = ''

    def is_final(self):
        return self.status == 'closed'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.passenger_id, (int, float)) or self.passenger_id < 0:
            found.append('passenger id: a number, not below 0')
        if not isinstance(self.points, (int, float)) or self.points < 0:
            found.append('points: a number, not below 0')
        if not isinstance(self.tier, str) or len(self.tier) > 80:
            found.append('tier: text of at most 80 characters')
        if not isinstance(self.last_activity, str) or len(self.last_activity) > 80:
            found.append('last activity: text of at most 80 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'passenger_id': {'screen': 'Passenger id', 'paper': 'PASSENGER ID', 'width': 14},
    'points': {'screen': 'Points', 'paper': 'POINTS', 'width': 8},
    'tier': {'screen': 'Tier', 'paper': 'TIER', 'width': 8},
    'last_activity': {'screen': 'Last activity', 'paper': 'LAST ACTIVITY', 'width': 15},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One account as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())


TIERS = {'blue': 0, 'silver': 2000, 'gold': 8000}


def tier_for(points):
    return max((tier for tier, needed in TIERS.items() if points >= needed), key=TIERS.get)
