"""Crew members and their duty: data class and status names."""
from dataclasses import dataclass

STATUSES = ('available', 'on_duty', 'resting')


@dataclass
class CrewMember:
    id: int = 0
    full_name: str = ''
    rank: str = 'deckhand'
    vessel_id: int = 0
    hours_this_week: float = 0.0
    certificate_until: str = ''
    status: str = 'available'
    created: str = ''

    def is_final(self):
        return self.status == 'resting'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.full_name, str) or len(self.full_name) > 120:
            found.append('full name: text of at most 120 characters')
        if not isinstance(self.rank, str) or len(self.rank) > 80:
            found.append('rank: text of at most 80 characters')
        if not isinstance(self.vessel_id, (int, float)) or self.vessel_id < 0:
            found.append('vessel id: a number, not below 0')
        if not isinstance(self.hours_this_week, (int, float)) or self.hours_this_week < 0:
            found.append('hours this week: a number, not below 0')
        if not isinstance(self.certificate_until, str) or len(self.certificate_until) > 80:
            found.append('certificate until: text of at most 80 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'full_name': {'screen': 'Full name', 'paper': 'FULL NAME', 'width': 11},
    'rank': {'screen': 'Rank', 'paper': 'RANK', 'width': 8},
    'vessel_id': {'screen': 'Vessel id', 'paper': 'VESSEL ID', 'width': 11},
    'hours_this_week': {'screen': 'Hours this week', 'paper': 'HOURS THIS WEEK', 'width': 17},
    'certificate_until': {'screen': 'Certificate until', 'paper': 'CERTIFICATE UNTIL', 'width': 19},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One crew member as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())


RANKS = ('master', 'mate', 'engineer', 'bosun', 'deckhand', 'steward')
